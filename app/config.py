# config.py
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

@dataclass
class ResearchConfig:
    # APIs - NUNCA en código, siempre en .env
    xai_api_key: str = field(default_factory=lambda: os.getenv("XAI_API_KEY"))
    gemini_api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY"))
    
    # Modelos
    modelo_grok: str = "grok-4.2-fast-reasoning"
    modelo_gemini: str = "gemini-3-flash"
    
    # Vectores - DINÁMICOS
    min_vectores: int = 5
    max_vectores: int = 20
    vectores_default: int = 7
    
    # Ejecución
    max_reintentos: int = 3
    pausa_entre_peticiones: float = 3.0
    timeout_peticion: int = 120
    max_tokens_grok: int = 8000
    max_tokens_gemini_sintesis: int = 65000
    
    # Paralelismo
    max_workers: int = 4  # Peticiones paralelas a Grok
    
    # Calidad
    score_minimo_aceptable: float = 0.6
    
    def validar(self):
        errores = []
        if not self.xai_api_key:
            errores.append("XAI_API_KEY no configurada")
        if not self.gemini_api_key:
            errores.append("GEMINI_API_KEY no configurada")
        if errores:
            raise EnvironmentError(
                f"Configuración incompleta:\n" + 
                "\n".join(f"  ✗ {e}" for e in errores)
            )
        return True

config = ResearchConfig()
