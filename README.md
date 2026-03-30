# 🚀 Rappi Competitive Intelligence System (MX)

Este sistema automatizado recolecta y analiza datos estratégicos (Precios, Disponibilidad y ETA) de competidores clave como **Uber Eats** y **DiDi Food**, comparándolos con **Rappi** en zonas críticas de Ciudad de México.

## 🛠️ Stack Tecnológico
- **Python 3.10+**: Lenguaje base del ecosistema.
- **Playwright**: Engine de automatización para SPAs (Single Page Applications) con evasión de detección de bots.
- **Pandas**: Limpieza, normalización y procesamiento de grandes volúmenes de datos.
- **Streamlit**: Dashboard interactivo para Business Intelligence en tiempo real.
- **Plotly**: Gráficos dinámicos para visualización de dispersión de precios.

## 📂 Estructura del Proyecto
- `scrapper.py`: Motor de recolección de datos con lógica de navegación humana.
- `dashboard.py`: Panel de control interactivo para visualizar los hallazgos.
- `requirements.txt`: Dependencias del entorno virtual.
- `datos_competencia.csv`: Dataset generado por el scraper (reemplazable por datos frescos).

## 🚀 Instalación y Ejecución

### 1. Preparar el Entorno
Se recomienda el uso de un entorno virtual (`venv`):
```bash
pip install -r requirements.txt
playwright install chromium