# core/quality_scorer.py
import requests
import json
from typing import Dict

class QualityScorer:
    """Evalúa la calidad de cada resultado de investigación."""
    
    def __init__(self, gemini_api_key: str, modelo: str):
        self.api_key = gemini_api_key
        self.modelo = modelo
    
    def evaluar(self, texto: str, objetivo: str, nombre_vector: str) -> Dict:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/"
            f"models/{self.modelo}:generateContent?key={self.api_key}"
        )
        
        system_instruction = """
Evalúa la calidad del siguiente texto de investigación.
Devuelve un JSON con esta estructura exacta:
{
    "score_global": 0.85,
    "metricas": {
        "relevancia": 0.9,
        "datos_duros": 0.8,
        "profundidad": 0.7,
        "actualidad": 0.9,
        "cobertura": 0.85
    },
    "datos_clave_encontrados": ["dato1", "dato2"],
    "lagunas": ["Lo que falta investigar"],
    "veredicto": "APROBADO|REPETIR|COMPLEMENTAR"
}
"""
        
        payload = {
            "contents": [{"parts": [{"text": (
                f"OBJETIVO: {objetivo}\n"
                f"VECTOR: {nombre_vector}\n"
                f"TEXTO:\n{texto[:15000]}"
            )}]}],
            "systemInstruction": {"parts": [{"text": system_instruction}]},
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json"
            }
        }
        
        try:
            response = requests.post(
                url, 
                headers={"Content-Type": "application/json"}, 
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            texto_json = data['candidates'][0]['content']['parts'][0]['text']
            return json.loads(texto_json)
        except Exception:
            return {
                "score_global": 0.5, 
                "veredicto": "NO_EVALUADO",
                "metricas": {}
            }
