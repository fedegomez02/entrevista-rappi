import streamlit as st
import pandas as pd
import plotly.express as px
import os

# 1. CONFIGURACIÓN PRO
st.set_page_config(page_title="Rappi Intelligence", page_icon="🚀", layout="wide")

# 2. CSS CUSTOM PARA MODO OSCURO TOTAL Y LEGIBILIDAD
st.markdown("""
    <style>
    /* Fondo oscuro general */
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    
    /* Panel lateral oscuro */
    [data-testid="stSidebar"] { background-color: #1A1C24 !important; border-right: 1px solid #3d3d3d; }
    [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] label { color: #FFFFFF !important; }
    
    /* Títulos y fuentes */
    h1 { color: #FF441F !important; font-weight: 800; }
    h3 { color: #E0E0E0 !important; }
    
    /* CAJA DIDI: Fondo claro con LETRA NEGRA para que se lea */
    .didi-box {
        background-color: #FFF3F0; 
        padding: 20px; 
        border-radius: 10px; 
        border-left: 5px solid #FF441F;
        color: #1A1A1A !important;
        margin-bottom: 20px;
    }
    .didi-box b, .didi-box p { color: #1A1A1A !important; }
    
    /* Dataframe oscuro */
    .stDataFrame { border: 1px solid #3d3d3d; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 Rappi: Intelligence Dashboard")
st.markdown("Análisis comparativo de precios y operatividad en tiempo real (CDMX).")

# 3. CARGA DE DATOS
@st.cache_data
def load_data(file_path):
    if not os.path.exists(file_path): 
        return None, None
    df = pd.read_csv(file_path)
    
    def limpiar_precio(valor):
        if pd.isna(valor) or str(valor).lower() in ["n/a", "cerrado", "failed", "come x $20 (sólo nuevos usuarios en rappi)"]:
            return None
        try:
            res = str(valor).replace('$', '').replace('MX', '').replace(',', '').strip()
            return float(res)
        except: 
            return None
            
    df['precio_num'] = df['precio_item'].apply(limpiar_precio)
    return df, df

# 4. CONTROLADOR DE FUENTE DE DATOS
st.sidebar.header("⚙️ Fuente de Datos")
data_source = st.sidebar.radio(
    "Seleccionar Entorno:",
    ["📊 Datos de Backup (Demo)", "🔴 Live Scrape (Producción)"]
)

# Determinamos qué archivo leer
archivo_csv = 'datos_backup.csv' if 'Backup' in data_source else 'datos_competencia.csv'

# Intentamos cargar el archivo seleccionado
datasets = load_data(archivo_csv)

if datasets[0] is not None:
    df_raw, df_plot = datasets

    # SIDEBAR: FILTROS
    st.sidebar.divider()
    st.sidebar.header("🎯 Filtros")
    zona_sel = st.sidebar.multiselect("Zonas CDMX", sorted(df_raw['zona'].unique()), default=df_raw['zona'].unique())
    plat_sel = st.sidebar.multiselect("Plataformas", sorted(df_raw['plataforma'].unique()), default=df_raw['plataforma'].unique())

    # Aplicamos filtros
    df_raw_filtered = df_raw[(df_raw['zona'].isin(zona_sel)) & (df_raw['plataforma'].isin(plat_sel))]
    df_plot_filtered = df_plot[(df_plot['zona'].isin(zona_sel)) & (df_plot['plataforma'].isin(plat_sel))]

    st.divider()

    # 5. MÉTRICAS
    st.markdown("### 📊 Salud de la Recolección")
    c1, c2, c3 = st.columns(3)
    with c1: 
        st.metric("Intentos", len(df_raw_filtered))
    with c2: 
        exitos = len(df_plot_filtered.dropna(subset=['precio_num']))
        st.metric("Tasa Extracción", f"{(exitos/len(df_raw_filtered)*100):.1f}%" if len(df_raw_filtered)>0 else "0%")
    with c3:
        cerrados = len(df_raw_filtered[df_raw_filtered['status'] == 'Failed'])
        st.metric("Tasa Cierre", f"{(cerrados/len(df_raw_filtered)*100):.1f}%" if len(df_raw_filtered)>0 else "0%")

    st.divider()

    # 6. GRÁFICO
    st.subheader("📉 Comparativa de Precios Base")
    fig = px.bar(df_plot_filtered, x='zona', y='precio_num', color='plataforma', barmode='group',
                 color_discrete_map={'Rappi': '#FF441F', 'Uber Eats': '#06C167', 'DiDi Food': '#4A4A4A'},
                 height=500, text_auto='.2f')
    fig.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # 7. SECCIÓN INFERIOR (Auditoría e Insights)
    col_raw, col_insights = st.columns([1.5, 1])
    
    with col_raw:
        st.subheader("📂 Auditoría de Datos")
        # ACÁ ESTÁ LA CORRECCIÓN: Agregada la columna 'tiempo_entrega'
        st.dataframe(df_raw_filtered[['fecha', 'zona', 'plataforma', 'precio_item', 'tiempo_entrega', 'status', 'disponibilidad']], use_container_width=True)
        
    with col_insights:
        st.subheader("🛡️ Desafíos y Soluciones")

        st.info("""
        **Hallazgo: DiDi Food (Bloqueo por Autenticación Estricta)**
        El portal web de DiDi Food implementa un muro de autenticación duro (OTP/SMS) al intentar acceder a los catálogos de los restaurantes. Al navegar mediante una instancia automatizada "en frío" (sin cookies de sesión), el backend detecta el acceso de invitado y bloquea la renderización del DOM, forzando recargas continuas de la página que destruyen el contexto de ejecución del scraper.

        **Solución Técnica Propuesta:**
        Para viabilizar la extracción continua en producción, se debe implementar la inyección de estado de sesión (`storage_state`) nativa de Playwright. 
        1. Se realiza una autenticación manual por única vez en el navegador.
        2. Se exportan las cookies y los tokens (Local Storage/Session Storage) a un archivo `state.json`.
        3. El scraper instancia el contexto de Chromium inyectando este archivo desde el arranque, bypasseando el login y accediendo a la data directamente como un usuario validado por la plataforma.
        """)
        
else:
    st.error(f"❌ Archivo '{archivo_csv}' no encontrado. Si seleccionaste 'Live Scrape', asegurate de correr 'scrapper.py' primero. Si seleccionaste 'Backup', asegurate de haber corrido 'generar_backup.py'.")