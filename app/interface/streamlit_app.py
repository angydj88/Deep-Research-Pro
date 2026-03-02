# app/interface/streamlit_app.py
import streamlit as st
import time
import json
import plotly.graph_objects as go
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
from app.core.orchestrator import ResearchOrchestrator
from app.core.vector_manager import NivelProfundidad
from app.config import ResearchConfig

# ==================== CONFIGURACIÓN ====================
st.set_page_config(
    page_title="Deep Research Hybrid",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CSS ====================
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
</style>
""", unsafe_allow_html=True)

def crear_radar_calidad(scores: dict):
    if not scores:
        return None
    nombres = list(scores.keys())
    valores = list(scores.values())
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
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=False,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400
    )
    return fig

def safe_filename(texto: str, extension: str = "md") -> str:
    import re
    nombre = re.sub(r'[^a-zA-Z0-9áéíóúñÁÉÍÓÚÑ_ -]', '', texto[:60])
    nombre = re.sub(r'[\s_]+', '_', nombre.strip())
    return f"DeepResearch_{nombre}.{extension}"

# ==================== MAIN ====================
def main():
    def secret_value(key: str) -> str:
        try:
            return st.secrets.get(key, "")
        except Exception:
            return ""

    xai_secret = secret_value("XAI_API_KEY")
    gemini_secret = secret_value("GEMINI_API_KEY")

    # SIDEBAR
    with st.sidebar:
        st.image("https://img.icons8.com/nolan/96/search.png", width=64)
        st.title("⚙️ Deep Research Hybrid")

        st.subheader("🔑 API Keys")
        xai_key_input = st.text_input("xAI API Key", type="password")
        gemini_key_input = st.text_input("Gemini API Key", type="password")

        st.divider()
        st.subheader("🎯 Nivel de Profundidad")
        nivel = st.select_slider(
            "Profundidad",
            options=["Rápido", "Estándar", "Profundo", "Exhaustivo"],
            value="Estándar"
        )
        nivel_map = {
            "Rápido": NivelProfundidad.RAPIDO,
            "Estándar": NivelProfundidad.ESTANDAR,
            "Profundo": NivelProfundidad.PROFUNDO,
            "Exhaustivo": NivelProfundidad.EXHAUSTIVO
        }
        
        st.divider()
        st.subheader("🔧 Avanzado")
        usar_secrets = st.toggle(
            "Usar API keys de .streamlit/secrets.toml",
            value=True,
            help="Si está activo, se usarán automáticamente XAI_API_KEY y GEMINI_API_KEY desde secrets.toml cuando existan."
        )

        xai_key = xai_key_input.strip()
        gemini_key = gemini_key_input.strip()

        if usar_secrets:
            xai_key = xai_key or xai_secret
            gemini_key = gemini_key or gemini_secret
            if xai_secret or gemini_secret:
                st.caption("✅ Secrets detectados: puedes dejar vacíos los campos de API keys")

        max_workers = st.slider("Hilos paralelos", 1, 8, 4)
        evaluar_calidad = st.checkbox("Evaluar calidad", value=True)
        formatos = st.multiselect(
            "Formatos de salida",
            ["markdown", "json"],
            default=["markdown", "json"]
        )
        
        categorias_extra = st.text_area("Categorías extra (una por línea)", placeholder="blockchain\nciberseguridad")
        categorias_excluir = st.multiselect("Excluir categorías", ["geopolitico", "sostenibilidad"])

    # CONTENIDO PRINCIPAL
    st.title("🔬 Deep Research Hybrid System")
    st.caption("Motor: Gemini 3 Flash + Grok-4-1-fast-reasoning")
    
    col1, col2 = st.columns([4, 1])
    with col1:
        objetivo = st.text_area(
            "🎯 Objetivo de investigación",
            placeholder="Informe técnico sobre n8n + Oracle en PYMES españolas 2026",
            height=120
        )
    with col2:
        ejecutar = st.button("🚀 INVESTIGAR", type="primary", use_container_width=True, disabled=not (xai_key and gemini_key and objetivo))

    if not (xai_key and gemini_key):
        st.warning("⚠️ Configura las dos API Keys en la barra lateral o activa 'Usar API keys de .streamlit/secrets.toml' en Ajustes Avanzados")
        return

    if ejecutar and objetivo:
        config = ResearchConfig()
        config.xai_api_key = xai_key
        config.gemini_api_key = gemini_key
        config.max_workers = max_workers
        
        orchestrator = ResearchOrchestrator(config)
        
        progress_bar = st.progress(0, text="Inicializando...")
        status_text = st.empty()
        
        def actualizar_ui(estado):
            progress_bar.progress(estado.progreso_global, text=f"Fase: {estado.fase}")
            status_text.metric("Fase", estado.fase, f"{estado.progreso_global:.0%}")
        
        cats_extra = [c.strip() for c in categorias_extra.split("\n") if c.strip()] if categorias_extra else None
        cats_excluir = categorias_excluir if categorias_excluir else None
        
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
                
                st.success(f"✅ Investigación completada en {resultado['metadata']['tiempo_total_segundos']:.1f}s")
                
                # Métricas
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Vectores", f"{resultado['metadata']['vectores_exitosos']}/{resultado['metadata']['vectores_totales']}")
                m2.metric("Score Promedio", f"{resultado['metadata']['score_promedio']:.0%}")
                m3.metric("Tiempo", f"{resultado['metadata']['tiempo_total_segundos']:.0f}s")
                m4.metric("Categorías", len(resultado['metadata']['categorias']))
                
                if resultado['metadata']['scores']:
                    st.subheader("📊 Mapa de Calidad por Vector")
                    fig = crear_radar_calidad(resultado['metadata']['scores'])
                    if fig:
                        st.plotly_chart(fig, width='stretch')
                
                st.subheader("📄 Informe Final")
                st.markdown(resultado['informe'])
                
                # Descargas seguras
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

if __name__ == "__main__":
    main()
