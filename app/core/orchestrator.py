# core/orchestrator.py
import time
import logging
from typing import Optional, Callable, List, Dict
from dataclasses import dataclass, field

from app.config import ResearchConfig
from app.core.vector_manager import (
    VectorManager, NivelProfundidad, PlanInvestigacion
)
from app.core.quality_scorer import QualityScorer
from app.models.grok_engine import GrokEngine
from app.models.gemini_engine import GeminiSynthesizer
from app.utils.exporters import Exporter

logger = logging.getLogger(__name__)

@dataclass
class EstadoInvestigacion:
    """Estado mutable que la UI puede consultar en tiempo real."""
    fase: str = "INICIALIZADO"
    progreso_global: float = 0.0
    vectores_completados: int = 0
    vectores_totales: int = 0
    vector_actual: str = ""
    errores: List[str] = field(default_factory=list)
    scores: Dict[str, float] = field(default_factory=dict)
    tiempo_inicio: float = field(default_factory=time.time)
    tiempo_total: float = 0.0


class ResearchOrchestrator:
    """Orquestador central del sistema de investigación."""
    
    def __init__(self, config: Optional[ResearchConfig] = None):
        self.config = config or ResearchConfig()
        self.config.validar()
        
        self.vector_manager = VectorManager(
            self.config.gemini_api_key,
            self.config.modelo_gemini
        )
        self.grok_engine = GrokEngine(
            api_key=self.config.xai_api_key,
            modelo=self.config.modelo_grok,
            max_workers=self.config.max_workers,
            max_reintentos=self.config.max_reintentos,
            pausa_entre_peticiones=self.config.pausa_entre_peticiones,
            max_tokens=self.config.max_tokens_grok
        )
        self.synthesizer = GeminiSynthesizer(
            self.config.gemini_api_key,
            self.config.modelo_gemini
        )
        self.scorer = QualityScorer(
            self.config.gemini_api_key,
            self.config.modelo_gemini
        )
        self.exporter = Exporter()
        self.estado = EstadoInvestigacion()
    
    def ejecutar(
        self,
        objetivo: str,
        nivel: NivelProfundidad = NivelProfundidad.ESTANDAR,
        categorias_extra: Optional[List[str]] = None,
        categorias_excluir: Optional[List[str]] = None,
        evaluar_calidad: bool = True,
        formatos_salida: Optional[List[str]] = None,
        callback_progreso: Optional[Callable] = None
    ) -> dict:
        """
        Ejecuta el pipeline completo de investigación.
        Retorna un diccionario con el informe y metadatos.
        """
        
        if formatos_salida is None:
            formatos_salida = ["markdown", "json"]
        
        inicio_total = time.time()
        
        # ── FASE 1: PLANIFICACIÓN ──
        self.estado.fase = "PLANIFICACIÓN"
        self.estado.progreso_global = 0.05
        logger.info("🧠 FASE 1: Generando plan de investigación...")
        
        if callback_progreso:
            callback_progreso(self.estado)
        
        plan = self.vector_manager.generar_plan(
            objetivo=objetivo,
            nivel=nivel,
            categorias_extra=categorias_extra,
            categorias_excluir=categorias_excluir
        )
        
        self.estado.vectores_totales = len(plan.vectores)
        self.estado.progreso_global = 0.10
        logger.info(
            f"✅ Plan generado: {len(plan.vectores)} vectores, "
            f"{plan.metadata['num_sub_vectores']} sub-vectores"
        )
        
        # ── FASE 2: EXTRACCIÓN PARALELA ──
        self.estado.fase = "EXTRACCIÓN"
        
        def _progress_callback(completados, total, nombre):
            self.estado.vectores_completados = completados
            self.estado.vector_actual = nombre
            self.estado.progreso_global = 0.10 + (completados / total) * 0.60
            if callback_progreso:
                callback_progreso(self.estado)
        
        logger.info(f"🔍 FASE 2: Ejecutando {len(plan.vectores)} vectores en paralelo...")
        
        resultados = self.grok_engine.ejecutar_batch(
            plan.vectores,
            callback_progreso=_progress_callback
        )
        
        # Backup de seguridad
        texto_bruto = self._consolidar_texto_bruto(plan)
        self.exporter.guardar_backup(texto_bruto, objetivo)
        
        # ── FASE 3: EVALUACIÓN DE CALIDAD ──
        if evaluar_calidad:
            self.estado.fase = "EVALUACIÓN"
            self.estado.progreso_global = 0.75
            logger.info("📊 FASE 3: Evaluando calidad...")
            
            for vector in plan.vectores:
                if vector.completado:
                    eval_result = self.scorer.evaluar(
                        vector.resultado_bruto, 
                        objetivo, 
                        vector.nombre
                    )
                    vector.score_calidad = eval_result.get('score_global', 0)
                    self.estado.scores[vector.nombre] = vector.score_calidad
                    
                    # Re-investigar vectores con calidad insuficiente
                    if (
                        eval_result.get('veredicto') == 'REPETIR' 
                        and vector.score_calidad < self.config.score_minimo_aceptable
                    ):
                        logger.warning(
                            f"🔄 Re-investigando '{vector.nombre}' "
                            f"(score: {vector.score_calidad})"
                        )
                        re_resultado = self.grok_engine._ejecutar_single(
                            vector.master_prompt + 
                            "\n\nAMPLÍA con más detalle: " + 
                            str(eval_result.get('lagunas', [])),
                            vector.nombre
                        )
                        if re_resultado.exitoso:
                            vector.resultado_bruto += (
                                "\n\n### AMPLIACIÓN:\n" + re_resultado.contenido
                            )
            
            if callback_progreso:
                callback_progreso(self.estado)
        
        # ── FASE 4: SÍNTESIS FINAL ──
        self.estado.fase = "SÍNTESIS"
        self.estado.progreso_global = 0.85
        logger.info("📝 FASE 4: Sintetizando informe final...")
        
        if callback_progreso:
            callback_progreso(self.estado)
        
        texto_consolidado = self._consolidar_texto_bruto(plan)
        informe_final = self.synthesizer.sintetizar(texto_consolidado, objetivo)
        
        # ── FASE 5: EXPORTACIÓN ──
        self.estado.fase = "EXPORTACIÓN"
        self.estado.progreso_global = 0.95
        
        archivos = self.exporter.exportar_multiformato(
            informe_final, objetivo, formatos_salida
        )
        
        # ── FINALIZACIÓN ──
        self.estado.fase = "COMPLETADO"
        self.estado.progreso_global = 1.0
        self.estado.tiempo_total = time.time() - inicio_total
        
        resultado_final = {
            "informe": informe_final,
            "archivos": archivos,
            "metadata": {
                "objetivo": objetivo,
                "nivel": nivel.value,
                "vectores_totales": len(plan.vectores),
                "vectores_exitosos": sum(
                    1 for v in plan.vectores if v.completado
                ),
                "scores": self.estado.scores,
                "score_promedio": (
                    sum(self.estado.scores.values()) / len(self.estado.scores) 
                    if self.estado.scores else 0
                ),
                "tiempo_total_segundos": self.estado.tiempo_total,
                "categorias": plan.metadata['categorias_usadas']
            }
        }
        
        if callback_progreso:
            callback_progreso(self.estado)
        
        return resultado_final
    
    def _consolidar_texto_bruto(self, plan: PlanInvestigacion) -> str:
        partes = [f"# OBJETIVO: {plan.objetivo}\n"]
        
        for v in plan.vectores:
            partes.append(f"\n## VECTOR [{v.categoria.upper()}]: {v.nombre}")
            partes.append(f"**Prioridad:** {v.prioridad}")
            partes.append(v.resultado_bruto)
            
            for sv in v.sub_vectores:
                if sv.resultado:
                    partes.append(f"\n### Sub-vector: {sv.nombre}")
                    partes.append(sv.resultado)
        
        return "\n\n".join(partes)
