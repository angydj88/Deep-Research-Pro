# models/grok_engine.py
import time
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Callable, Optional
from openai import OpenAI
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ResultadoBusqueda:
    vector_nombre: str
    contenido: str
    tokens_usados: int
    tiempo_segundos: float
    exitoso: bool
    intentos: int


class GrokEngine:
    """Motor de extracción con paralelismo controlado y rate limiting."""
    
    def __init__(
        self, 
        api_key: str, 
        modelo: str = "grok-4.2-fast-reasoning",
        max_workers: int = 4,
        max_reintentos: int = 3,
        pausa_entre_peticiones: float = 3.0,
        max_tokens: int = 8000,
        timeout: int = 120
    ):
        self.client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")
        self.modelo = modelo
        self.max_workers = max_workers
        self.max_reintentos = max_reintentos
        self.pausa = pausa_entre_peticiones
        self.max_tokens = max_tokens
        self.timeout = timeout
        self._last_request_time = 0
    
    def _rate_limit(self):
        """Garantiza pausa mínima entre peticiones."""
        elapsed = time.time() - self._last_request_time
        if elapsed < self.pausa:
            time.sleep(self.pausa - elapsed)
        self._last_request_time = time.time()
    
    def _ejecutar_single(self, prompt: str, nombre: str) -> ResultadoBusqueda:
        """Ejecuta una búsqueda individual con reintentos exponenciales."""
        inicio = time.time()
        
        for intento in range(1, self.max_reintentos + 1):
            try:
                self._rate_limit()
                
                response = self.client.chat.completions.create(
                    model=self.modelo,
                    messages=[
                        {"role": "system", "content": prompt},
                        {
                            "role": "user", 
                            "content": (
                                "Ejecuta la investigación ahora con datos "
                                "en tiempo real. Informe técnico completo."
                            )
                        }
                    ],
                    temperature=0.2,
                    max_tokens=self.max_tokens
                )
                
                contenido = response.choices[0].message.content
                tokens = response.usage.total_tokens if response.usage else 0
                
                logger.info(f"✅ Vector '{nombre}' completado ({tokens} tokens)")
                
                return ResultadoBusqueda(
                    vector_nombre=nombre,
                    contenido=contenido,
                    tokens_usados=tokens,
                    tiempo_segundos=time.time() - inicio,
                    exitoso=True,
                    intentos=intento
                )
                
            except Exception as e:
                wait_time = (2 ** intento) * 5  # Backoff exponencial: 10s, 20s, 40s
                logger.warning(
                    f"⚠️ Vector '{nombre}' intento {intento}/{self.max_reintentos} "
                    f"falló: {e}. Esperando {wait_time}s..."
                )
                time.sleep(wait_time)
        
        return ResultadoBusqueda(
            vector_nombre=nombre,
            contenido=f"[ERROR] Agotados {self.max_reintentos} intentos para '{nombre}'",
            tokens_usados=0,
            tiempo_segundos=time.time() - inicio,
            exitoso=False,
            intentos=self.max_reintentos
        )
    
    def ejecutar_batch(
        self, 
        vectores: list,
        callback_progreso: Optional[Callable] = None
    ) -> List[ResultadoBusqueda]:
        """
        Ejecuta múltiples vectores en paralelo con pool de threads.
        El callback permite actualizar barras de progreso en la UI.
        """
        resultados = []
        total = len(vectores)
        completados = 0
        
        # ThreadPool porque las llamadas son I/O-bound (red)
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(
                    self._ejecutar_single, 
                    v.master_prompt, 
                    v.nombre
                ): v 
                for v in vectores
            }
            
            for future in as_completed(futures):
                vector = futures[future]
                resultado = future.result()
                
                # Escribir resultado en el objeto Vector
                vector.resultado_bruto = resultado.contenido
                vector.completado = resultado.exitoso
                vector.tiempo_ejecucion = resultado.tiempo_segundos
                vector.intentos_realizados = resultado.intentos
                
                # Ejecutar sub-vectores si existen
                if vector.sub_vectores and resultado.exitoso:
                    for sv in vector.sub_vectores:
                        sv_result = self._ejecutar_single(sv.prompt, sv.nombre)
                        sv.resultado = sv_result.contenido
                
                resultados.append(resultado)
                completados += 1
                
                if callback_progreso:
                    callback_progreso(completados, total, vector.nombre)
        
        return resultados
