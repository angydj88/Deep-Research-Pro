# app/core/vector_manager.py
import json
import requests
import re
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum


def clean_json_response(text: str) -> str:
    """Limpia JSON inválido generado por Gemini"""
    text = re.sub(r'```json\s*|\s*```', '', text, flags=re.IGNORECASE)
    text = text.strip()
    text = re.sub(r',\s*(\]|\})', r'\1', text)
    text = re.sub(r',+', ',', text)
    text = re.sub(r',\s*$', '', text)
    return text


def safe_get_subvector(sv: dict) -> dict:
    """Extrae nombre y prompt de forma segura (acepta variaciones de Gemini)"""
    nombre = (
        sv.get('nombre') or
        sv.get('name') or
        sv.get('titulo') or
        sv.get('title') or
        "Sub-vector sin nombre"
    )
    prompt = (
        sv.get('prompt') or
        sv.get('descripcion') or
        sv.get('description') or
        sv.get('instruccion') or
        "Prompt no proporcionado"
    )
    return {"nombre": nombre, "prompt": prompt}


class NivelProfundidad(Enum):
    RAPIDO = "rapido"
    ESTANDAR = "estandar"
    PROFUNDO = "profundo"
    EXHAUSTIVO = "exhaustivo"


@dataclass
class SubVector:
    nombre: str
    prompt: str
    resultado: str = ""
    score_calidad: float = 0.0


@dataclass
class Vector:
    nombre: str
    categoria: str
    master_prompt: str
    prioridad: int = 5
    sub_vectores: List[SubVector] = field(default_factory=list)
    resultado_bruto: str = ""
    score_calidad: float = 0.0
    tiempo_ejecucion: float = 0.0
    intentos_realizados: int = 0
    completado: bool = False


@dataclass
class PlanInvestigacion:
    objetivo: str
    nivel: NivelProfundidad
    vectores: List[Vector] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)


class VectorManager:
    """Gestiona la generación dinámica y adaptativa de vectores."""

    CATEGORIAS_DISPONIBLES = {
        "mercado": "Análisis de mercado, TAM/SAM/SOM, segmentos",
        "competencia": "Competidores directos e indirectos, MOAT",
        "financiero": "Modelos de ingresos, unit economics, márgenes",
        "tecnologico": "Stack tecnológico, infraestructura, innovación",
        "regulatorio": "Marco legal, compliance, barreras regulatorias",
        "usuario": "Comportamiento del usuario, UX, retención",
        "operacional": "Cadena de valor, logística, eficiencia",
        "talento": "Equipo necesario, mercado laboral, cultura",
        "riesgos": "Análisis de riesgos, escenarios adversos",
        "tendencias": "Macrotendencias, señales débiles, futurología",
        "geopolitico": "Factores geopolíticos, comercio internacional",
        "sostenibilidad": "ESG, impacto ambiental, economía circular",
        "datos": "Estrategia de datos, privacidad, monetización",
        "partnerships": "Alianzas estratégicas, ecosistema, integraciones",
        "go_to_market": "Estrategia de lanzamiento, canales, pricing",
        "propiedad_intelectual": "Patentes, trade secrets, libertad para operar",
        "psicologico": "Sesgos cognitivos del mercado, percepción de marca",
        "supply_chain": "Cadena de suministro, dependencias, resiliencia",
        "customer_success": "Onboarding, churn, NPS, lifetime value",
        "exit_strategy": "Opciones de salida, valoración, M&A landscape"
    }

    NIVELES_CONFIG = {
        NivelProfundidad.RAPIDO: {"num_vectores": 5, "sub_vectores": False, "categorias_forzadas": ["mercado", "competencia", "financiero", "tecnologico", "riesgos"]},
        NivelProfundidad.ESTANDAR: {"num_vectores": 7, "sub_vectores": False, "categorias_forzadas": None},
        NivelProfundidad.PROFUNDO: {"num_vectores": 10, "sub_vectores": True, "sub_vectores_por_vector": 3, "categorias_forzadas": None},
        NivelProfundidad.EXHAUSTIVO: {"num_vectores": 15, "sub_vectores": True, "sub_vectores_por_vector": 4, "categorias_forzadas": None, "validacion_cruzada": True}
    }

    def __init__(self, gemini_api_key: str, modelo: str):
        self.api_key = gemini_api_key
        self.modelo = modelo

    def generar_plan(
        self,
        objetivo: str,
        nivel: NivelProfundidad = NivelProfundidad.ESTANDAR,
        categorias_extra: Optional[List[str]] = None,
        categorias_excluir: Optional[List[str]] = None
    ) -> PlanInvestigacion:

        config_nivel = self.NIVELES_CONFIG[nivel]
        num_vectores = config_nivel["num_vectores"]

        categorias_texto = "\n".join(
            f"- {k}: {v}" for k, v in self.CATEGORIAS_DISPONIBLES.items()
            if not categorias_excluir or k not in categorias_excluir
        )

        if categorias_extra:
            for cat in categorias_extra:
                categorias_texto += f"\n- {cat}: Categoría personalizada del usuario"

        system_instruction = f"""
Eres un Arquitecto de Sistemas de Inteligencia de Negocios de élite.

MISIÓN: Desglosa el objetivo en exactamente {num_vectores} Vectores de Investigación.

RESPONDE **ÚNICAMENTE** con JSON válido. NADA de texto antes ni después.

ESTRUCTURA EXACTA (sin comas trailing):
[
  {{
    "vector_nombre": "Nombre descriptivo",
    "categoria": "nombre_categoria",
    "prioridad": 1,
    "master_prompt": "El prompt completo aquí...",
    "sub_vectores": [
      {{"nombre": "Sub1", "prompt": "Prompt específico..."}}   // solo si aplica
    ]
  }}
]

REGLAS:
- Usa siempre las claves exactas: "vector_nombre", "categoria", "prioridad", "master_prompt", "sub_vectores"
- En sub_vectores usa siempre "nombre" y "prompt"
- MECE, datos duros, cero marketing
"""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.modelo}:generateContent?key={self.api_key}"

        payload = {
            "contents": [{"parts": [{"text": f"Objetivo: {objetivo}"}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
        }

        response = requests.post(url, headers={"Content-Type": "application/json"}, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()

        texto_json = data['candidates'][0]['content']['parts'][0]['text']
        texto_json_limpio = clean_json_response(texto_json)
        vectores_raw = json.loads(texto_json_limpio)

        vectores = []
        for v in vectores_raw:
            sub_vectores = []
            if config_nivel.get('sub_vectores') and 'sub_vectores' in v:
                for sv in v.get('sub_vectores', []):
                    safe_sv = safe_get_subvector(sv)
                    sub_vectores.append(SubVector(nombre=safe_sv["nombre"], prompt=safe_sv["prompt"]))

            vectores.append(Vector(
                nombre=v.get('vector_nombre', 'Vector sin nombre'),
                categoria=v.get('categoria', 'general'),
                master_prompt=v.get('master_prompt', 'Prompt no generado'),
                prioridad=v.get('prioridad', 5),
                sub_vectores=sub_vectores
            ))

        vectores.sort(key=lambda x: x.prioridad)

        plan = PlanInvestigacion(
            objetivo=objetivo,
            nivel=nivel,
            vectores=vectores,
            metadata={
                "num_vectores": len(vectores),
                "num_sub_vectores": sum(len(v.sub_vectores) for v in vectores),
                "categorias_usadas": list(set(v.categoria for v in vectores)),
                "nivel": nivel.value
            }
        )

        return plan
