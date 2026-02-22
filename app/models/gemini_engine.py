# models/gemini_engine.py
import requests
import logging

logger = logging.getLogger(__name__)

class GeminiSynthesizer:
    """Motor de síntesis final usando Gemini."""
    
    def __init__(self, api_key: str, modelo: str):
        self.api_key = api_key
        self.modelo = modelo
    
    def sintetizar(self, texto_bruto: str, objetivo: str) -> str:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/"
            f"models/{self.modelo}:generateContent?key={self.api_key}"
        )
        
        system_instruction = """
Eres un Editor Jefe de Datos de máximo nivel. Recibirás texto bruto 
de múltiples investigaciones paralelas.

Tu trabajo es fusionar, deduplicar y estructurar en un Mega-Informe 
Definitivo optimizado para entrenamiento de IA.

REGLAS INQUEBRANTABLES:
1. Markdown jerárquico: # → ## → ### → ####
2. CERO tablas. Listas con guiones.
3. Mantén TODOS los datos duros, cifras, URLs, nombres.
4. Elimina redundancias y paja conversacional.
5. Añade una sección final "## Conclusiones y Señales Clave"
6. Incluye un "## Mapa de Datos" al inicio con resumen ejecutivo.
7. Si hay contradicciones entre vectores, señálalas explícitamente.
8. Marca el nivel de confianza de cada dato: [ALTA], [MEDIA], [BAJA].
"""
        
        payload = {
            "contents": [{"parts": [{"text": (
                f"OBJETIVO: {objetivo}\n\nTEXTO BRUTO:\n{texto_bruto}"
            )}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 65000
            }
        }
        
        try:
            response = requests.post(
                url, 
                headers={"Content-Type": "application/json"}, 
                json=payload,
                timeout=180
            )
            response.raise_for_status()
            data = response.json()
            return data['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            logger.error(f"Error en síntesis: {e}")
            return texto_bruto
