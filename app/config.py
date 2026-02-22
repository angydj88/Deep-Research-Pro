# app/config.py
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class ResearchConfig:
    """
    Configuración centralizada - Deep Research Hybrid (Feb 2026)
    """

    # ==================== API KEYS ====================
    xai_api_key: str = field(default_factory=lambda: os.getenv("XAI_API_KEY"))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))

    # ==================== MODELOS (CORRECTOS FEB 2026) ====================
    modelo_grok: str = "grok-4-1-fast-reasoning"
    
    # 🔥 GEMINI 3 FLASH (rápido y económico) - YA CONFIGURADO
    modelo_gemini: str = "gemini-3-flash-preview"

    # Si más adelante quieres el más potente, cambia solo esta línea:
    # modelo_gemini: str = "gemini-3.1-pro-preview"

    # ==================== VECTORES DINÁMICOS ====================
    min_vectores: int = 5
    max_vectores: int = 20
    vectores_default: int = 7

    # ==================== EJECUCIÓN ====================
    max_reintentos: int = 3
    pausa_entre_peticiones: float = 3.0
    timeout_peticion: int = 120
    max_tokens_grok: int = 8000
    max_tokens_gemini_sintesis: int = 65000

    # ==================== PARALELISMO ====================
    max_workers: int = 4

    # ==================== CALIDAD ====================
    score_minimo_aceptable: float = 0.6

    def validar(self) -> bool:
        errores = []
        if not self.xai_api_key:
            errores.append("XAI_API_KEY no configurada")
        if not self.gemini_api_key:
            errores.append("GEMINI_API_KEY no configurada")
        
        if errores:
            raise EnvironmentError(
                "❌ Configuración incompleta:\n" + "\n".join(f"  ✗ {e}" for e in errores)
            )
        return True


# Instancia global
config = ResearchConfig()
