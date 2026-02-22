# interface/streamlit_app.py
import os
import sys
import json

# Parche de rutas: Forzar a Python a reconocer la carpeta raíz del repositorio
# Esto sube dos niveles: desde app/interface/streamlit_app.py hasta la raíz
ruta_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
if ruta_raiz not in sys.path:
    sys.path.insert(0, ruta_raiz) # insert(0) le da prioridad máxima

# --- A PARTIR DE AQUÍ TUS IMPORTS ORIGINALES ---
import streamlit as st
from app.core.orchestrator import ResearchOrchestrator
# (continúa con el resto de tus imports...)
import streamlit as st
import time
import json
import plotly.graph_objects as go
from app.core.orchestrator import ResearchOrchestrator
from app.core.vector_manager import NivelProfundidad
from app.config import ResearchConfig


# ── Configuración de página ──
st.set_page_config(
    page_title="Deep Research Hybrid",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS personalizado ──
st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #0f3460;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
    }
    .vector-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8em;
        font-weight: bold;
    }
    .badge-completado { background: #1b5e20; color: #a5d6a7; }
    .badge-error { background: #b71c1c; color: #ef9a9a; }
    .badge-pendiente { background: #e65100; color: #ffcc80; }
</style>
""", unsafe_allow_html=True)


def crear_radar_calidad(scores: dict):
    """Genera un gráfico radar de calidad de vectores."""
    if not scores:
        return None
    
    nombres = list(scores.keys())
    valores = list(scores.values())
    # Cerrar el polígono
    nombres.append(nombres[0])
    valores.append(valores[0])
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=valores,
        theta=nombres,
        fill='toself',
        fillcolor='rgba(0, 176, 255, 0.2)',
        line=dict(color='#00b0ff', width=2),
        name='Calidad'
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1]),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400
    )
    return fig


def main():
    # ── SIDEBAR ──
    with st.sidebar:
        st.image("https://img.icons8.com/nolan/96/search.png", width=64)
        st.title("⚙️ Configuración")
        
        st.subheader("🔑 API Keys")
        xai_key = st.text_input(
            "xAI API Key", 
            type="password", 
            help="Tu clave de api.x.ai"
        )
        gemini_key = st.text_input(
            "Gemini API Key", 
            type="password", 
            help="Tu clave de Google AI Studio"
        )
        
        st.divider()
        st.subheader("🎯 Nivel de Profundidad")
        
        nivel = st.select_slider(
            "Profundidad",
            options=["Rápido", "Estándar", "Profundo", "Exhaustivo"],
            value="Estándar",
            help="Más profundidad = más vectores = más tiempo y coste"
        )
        
        nivel_map = {
            "Rápido": NivelProfundidad.RAPIDO,
            "Estándar": NivelProfundidad.ESTANDAR,
            "Profundo": NivelProfundidad.PROFUNDO,
            "Exhaustivo": NivelProfundidad.EXHAUSTIVO
        }
        
        st.divider()
        st.subheader("🔧 Avanzado")
        
        max_workers = st.slider(
            "Hilos paralelos", 
            1, 8, 4, 
            help="Peticiones simultáneas a Grok"
        )
        evaluar_calidad = st.checkbox(
            "Evaluar calidad", 
            value=True,
            help="Gemini evalúa cada resultado y re-investiga si es necesario"
        )
        
        formatos = st.multiselect(
            "Formatos de salida",
            ["markdown", "json", "pdf", "docx"],
            default=["markdown", "json"]
        )
        
        st.divider()
        categorias_extra = st.text_area(
            "Categorías extra (una por línea)",
            placeholder="blockchain\nciberseguridad_industrial",
            help="Añade categorías de investigación personalizadas"
        )
        categorias_excluir = st.multiselect(
            "Excluir categorías",
            [
                "geopolitico", "sostenibilidad", 
                "propiedad_intelectual", "exit_strategy"
            ]
        )
    
    # ── CONTENIDO PRINCIPAL ──
    st.title("🔬 Deep Research Hybrid System")
    st.caption("Motor: Gemini 3 Pro (Planificación + Síntesis) | Grok (Extracción Web)")
    
    # Input del objetivo
    col1, col2 = st.columns([4, 1])
    with col1:
        objetivo = st.text_area(
            "🎯 Objetivo de investigación",
            placeholder=(
                "Análisis completo del mercado de computación cuántica "
                "para inversión en 2025: players, tecnologías, riesgos y "
                "oportunidades de entrada"
            ),
            height=100
        )
    with col2:
        st.write("")
        st.write("")
        ejecutar = st.button(
            "🚀 INVESTIGAR", 
            type="primary", 
            use_container_width=True,
            disabled=not (xai_key and gemini_key and objetivo)
        )
    
    if not (xai_key and gemini_key):
        st.warning("⚠️ Configura ambas API Keys en la barra lateral para comenzar.")
        return
    
    if ejecutar and objetivo:
        # Preparar configuración
        config = ResearchConfig()
        config.xai_api_key = xai_key
        config.gemini_api_key = gemini_key
        config.max_workers = max_workers
        
        orchestrator = ResearchOrchestrator(config)
        
        # Contenedores de UI para actualización en tiempo real
        col_progress, col_status = st.columns([3, 1])
        
        with col_progress:
            progress_bar = st.progress(0, text="Inicializando...")
        with col_status:
            status_text = st.empty()
        
        fase_container = st.empty()
        vectores_container = st.container()
        
        # Callback para actualizar la UI
        def actualizar_ui(estado):
            progress_bar.progress(
                estado.progreso_global,
                text=f"Fase: {estado.fase} | "
                     f"{estado.vectores_completados}/{estado.vectores_totales} vectores"
            )
            status_text.metric(
                "Fase", 
                estado.fase,
                delta=f"{estado.progreso_global:.0%}"
            )
        
        # Parsear categorías extra
        cats_extra = None
        if categorias_extra.strip():
            cats_extra = [
                c.strip() for c in categorias_extra.split("\n") if c.strip()
            ]
        
        cats_excluir = categorias_excluir if categorias_excluir else None
        
        # EJECUTAR
        with st.spinner("Investigación en curso..."):
            try:
                resultado = orchestrator.ejecutar(
                    objetivo=objetivo,
                    nivel=nivel_map[nivel],
                    categorias_extra=cats_extra,
                    categorias_excluir=cats_excluir,
                    evaluar_calidad=evaluar_calidad,
                    formatos_salida=formatos,
                    callback_progreso=actualizar_ui
                )
                
                # ── RESULTADOS ──
                st.success(
                    f"✅ Investigación completada en "
                    f"{resultado['metadata']['tiempo_total_segundos']:.1f}s"
                )
                
                # Métricas resumen
                m1, m2, m3, m4 = st.columns(4)
                m1.metric(
                    "Vectores",
                    f"{resultado['metadata']['vectores_exitosos']}/"
                    f"{resultado['metadata']['vectores_totales']}"
                )
                m2.metric(
                    "Score Promedio",
                    f"{resultado['metadata']['score_promedio']:.0%}"
                )
                m3.metric(
                    "Tiempo",
                    f"{resultado['metadata']['tiempo_total_segundos']:.0f}s"
                )
                m4.metric(
                    "Categorías",
                    len(resultado['metadata']['categorias'])
                )
                
                # Radar de calidad
                if resultado['metadata']['scores']:
                    st.subheader("📊 Mapa de Calidad por Vector")
                    fig = crear_radar_calidad(resultado['metadata']['scores'])
                    if fig:
                        st.plotly_chart(fig, width='stretch')
                
                # Informe final
                st.subheader("📄 Informe Final")
                st.markdown(resultado['informe'])
                
                # === DESCARGAS SEGURAS (100% corregido) ===
                def safe_filename(texto: str, extension: str = "md") -> str:
                    import re
                    nombre = re.sub(r'[^a-zA-Z0-9áéíóúñÁÉÍÓÚÑ_ -]', '', texto[:60])
                    nombre = re.sub(r'[\s_]+', '_', nombre.strip())
                    return f"DeepResearch_{nombre}.{extension}"
                
                st.subheader("📥 Descargas")
                col_dl1, col_dl2 = st.columns(2)
                
                with col_dl1:
                    st.download_button(
                        "⬇️ Descargar Markdown",
                        resultado['informe'],
                        file_name=safe_filename(objetivo),
                        mime="text/markdown"
                    )
                
                with col_dl2:
                    st.download_button(
                        "⬇️ Descargar Metadata JSON",
                        json.dumps(resultado['metadata'], indent=2, ensure_ascii=False),
                        file_name=safe_filename(objetivo, "json"),
                        mime="application/json"
                    )
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.exception(e)
