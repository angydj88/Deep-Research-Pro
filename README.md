**✅ ¡Aquí tienes el README.md completo, profesional y listo para copiar-pegar!**

Crea un archivo `README.md` en la raíz de tu repositorio y pega esto exactamente:

```markdown
# 🔬 Deep Research Hybrid

**Sistema de investigación profunda híbrido impulsado por IA**  
Gemini 3 Pro (planificación + síntesis) + Grok-4 (extracción paralela en tiempo real)

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.45+-FF4B4B.svg)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ✨ Características principales

- **Vectores de investigación dinámicos y adaptativos** (5 a 20 vectores según nivel de profundidad)
- **Ejecución paralela** con Grok (hasta 8 hilos simultáneos)
- **Sistema de calidad automática** con re-investigación inteligente de vectores débiles
- **Interfaz web profesional** con Streamlit (progreso en tiempo real + radar de calidad)
- **Exportación multi-formato**: Markdown, JSON, PDF y DOCX
- **Docker listo para producción** (una sola línea para lanzar)
- **100 % seguro**: claves en `.env`, nunca hardcodeadas
- **Optimizado para entrenamiento de IA**: informes en Markdown jerárquico plano perfecto

---

## 🚀 Quick Start (recomendado)

```bash
git clone https://github.com/tuusuario/deep-research-hybrid.git
cd deep-research-hybrid

# 1. Copia el archivo de ejemplo
cp .env.example .env

# 2. Edita .env con tus claves
#    XAI_API_KEY=...
#    GEMINI_API_KEY=...

# 3. Lanza con Docker
docker-compose up --build
```

Abre tu navegador en **http://localhost:8501**

---

## 📋 Instalación manual (opcional)

```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/interface/streamlit_app.py
```

---

## 🔑 Configuración (.env)

```env
XAI_API_KEY=xai-tu_clave_aqui
GEMINI_API_KEY=AIza-tu_clave_aqui
```

> **Nunca subas el archivo `.env` a GitHub** (ya está en `.gitignore`)

---

## 🏗️ Estructura del proyecto

```bash
deep-research-hybrid/
├── app/
│   ├── core/           # Orquestador, vectores dinámicos, quality scorer
│   ├── models/         # Gemini + Grok engines
│   ├── interface/      # Streamlit UI
│   └── utils/          # Logger, exporters, rate limiter
├── data/
│   ├── reports/        # Informes generados
│   └── backups/        # Backups automáticos
├── tests/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 📊 Niveles de profundidad disponibles

| Nivel       | Vectores | Sub-vectores | Tiempo aprox. | Uso recomendado          |
|-------------|----------|--------------|---------------|--------------------------|
| Rápido      | 5        | No           | 2-4 min       | Validaciones rápidas     |
| Estándar    | 7        | No           | 5-8 min       | Uso diario               |
| Profundo    | 10       | Sí (3 por vector) | 12-18 min | Análisis serio           |
| Exhaustivo  | 15-20    | Sí (4 por vector) | 25-40 min | Due diligence / inversión|

---

## 🛠️ Tecnologías utilizadas

- **LLMs**: Grok-4.2 (xAI) + Gemini 3.0 Pro (Google)
- **Framework UI**: Streamlit
- **Paralelismo**: ThreadPoolExecutor + rate limiting
- **Calidad**: Evaluador automático con re-investigación
- **Despliegue**: Docker + docker-compose
- **Exportación**: Markdown → PDF (WeasyPrint) + DOCX

---

## 📈 Próximas mejoras (Roadmap)

- [ ] Versión multi-usuario / SaaS
- [ ] Integración con bases de conocimiento propias (RAG)
- [ ] Modo agente autónomo continuo
- [ ] Dashboard de historial de investigaciones
- [ ] Soporte para Grok-4.5 y Gemini 3.5 Flash

---

## 📄 Licencia

Este proyecto está bajo licencia **MIT**. Puedes usarlo libremente en proyectos personales y comerciales.

---

## 👨‍💻 Autor

**Pedro** – Arquitecto de Soluciones Senior  
📍 Sevilla, España  
LinkedIn: [tu-perfil](https://linkedin.com/in/tu-perfil)  
Si te gusta el proyecto, ¡dale una estrella ⭐!

---

**¿Quieres el informe completo en Markdown listo para IA?**  
¡Lanza la app y compruébalo tú mismo!

---

**Made with ❤️ and a lot of Grok + Gemini**
