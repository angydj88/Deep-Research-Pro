# app/config.py
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


@dataclass
class ResearchConfig:
    """
    Configuración centralizada y segura del sistema Deep Research Hybrid.
    NUNCA hardcodees claves aquí. Todo debe venir del .env
    """

    # ==================== API KEYS ====================
    xai_api_key: str = field(
        default_factory=lambda: os.getenv("XAI_API_KEY")
    )
    gemini_api_key: str = field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY")
    )

    # ==================== MODELOS (ACTUALIZADOS FEB 2026) ====================
    modelo_grok: str = "grok-4.1-fast-reasoning"
    

    modelo_gemini: str = "gemini-3-flash-preview"   # ← Modelo recomendado

    # Alternativas rápidas (descomenta la que prefieras):
    # modelo_gemini: str = "gemini-3-pro"          # Versión estable
    # modelo_gemini: str = "gemini-3-flash"        # Más rápido y barato

    # ==================== VECTORES DINÁMICOS ====================
    min_vectores: int = 5
    max_vectores: int = 20
    vectores_default: int = 7

    # ==================== EJECUCIÓN Y TIMEOUTS ====================
    max_reintentos: int = 3
    pausa_entre_peticiones: float = 3.0          # segundos entre llamadas
    timeout_peticion: int = 120                  # segundos
    max_tokens_grok: int = 8000
    max_tokens_gemini_sintesis: int = 65000

    # ==================== PARALELISMO ====================
    max_workers: int = 4                         # hilos simultáneos para Grok

    # ==================== CALIDAD ====================
    score_minimo_aceptable: float = 0.6          # 0.0 a 1.0

    def validar(self) -> bool:
        """Valida que las claves esenciales estén configuradas."""
        errores = []
        
        if not self.xai_api_key:
            errores.append("XAI_API_KEY no configurada en .env")
        if not self.gemini_api_key:
            errores.append("GEMINI_API_KEY no configurada en .env")
        
        if errores:
            raise EnvironmentError(
                "❌ Configuración incompleta:\n" +
                "\n".join(f"   ✗ {e}" for e in errores)
            )
        
        return True


# Instancia global (se importa en todos los módulos)
config = ResearchConfig()
