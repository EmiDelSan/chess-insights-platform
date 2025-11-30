import streamlit as st
import pandas as pd
from neo4j import GraphDatabase
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os

st.set_page_config(
    page_title="Chess Insights Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Fondo General Negro Mate */
    .stApp {
        background-color: #0E1117;
    }
    
    /* Sidebar un poco más claro */
    [data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }

    h1, h2, h3 {
        color: #E6EDF3 !important;
        font-weight: 600;
    }
    
    p, label, .stMarkdown {
        color: #C9D1D9 !important;
    }

    /* Tarjetas de Métricas (KPIs) */
    div[data-testid="stMetric"] {
        background-color: #161B22;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #30363D;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    div[data-testid="stMetricLabel"] {
        color: #8B949E !important;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        color: #58A6FF !important; /* Azul técnico */
        font-weight: 700;
    }

    /* Tablas */
    div[data-testid="stDataFrame"] {
        border: 1px solid #30363D;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_driver():
    uri = os.getenv("DB_URI", "bolt://neo4j-db:7687")
    auth = (os.getenv("DB_USER", "neo4j"), os.getenv("DB_PASS", "ajedrez123"))
    return GraphDatabase.driver(uri, auth=auth)

def run_query(query, params=None):
    try:
        driver = get_driver()
        with driver.session() as session:
            result = session.run(query, params)
            return [r.data() for r in result]
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return []

def build_where_clause(base_conditions, extra_condition=None):
    """Constructor de cláusulas WHERE para evitar errores de sintaxis"""
    conditions = base_conditions.copy()
    if extra_condition:
        conditions.append(extra_condition)
    
    if not conditions:
        return ""
    return "WHERE " + " AND ".join(conditions)

st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/6/6f/ChessSet.jpg", use_column_width=True)
st.sidebar.header("CONFIGURACIÓN")

try:
    channels_data = run_query("MATCH (c:Canal) RETURN c.nombre as nombre")
    all_channels = [c['nombre'] for c in channels_data]
except:
    all_channels = []

selected_channel = st.sidebar.selectbox("Seleccionar Canal", ["Todos"] + all_channels)

base_conditions = []
params = {}

if selected_channel != "Todos":
    base_conditions.append("c.nombre = $channel_name")
    params["channel_name"] = selected_channel

st.title("Chess Insights Analytics")
st.markdown(f"Dashboard de Inteligencia de Datos | Canal Objetivo: **{selected_channel.upper()}**")
st.divider()

where_kpi = build_where_clause(base_conditions)
kpi_query = f"""
MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
{where_kpi}
RETURN 
    count(DISTINCT v) as videos,
    count(r) as comentarios,
    avg(r.sentimiento) as sentimiento,
    sum(v.views) as vistas_totales
"""
data_kpi = run_query(kpi_query, params)
kpis = data_kpi[0] if data_kpi else {}

c1, c2, c3, c4 = st.columns(4)
c1.metric("Videos Analizados", kpis.get('videos', 0))
c2.metric("Volumen Comentarios", kpis.get('comentarios', 0))
c3.metric("Sentimiento Neto", f"{kpis.get('sentimiento', 0):.2f}")
vistas = kpis.get('vistas_totales', 0)
c4.metric("Alcance Total (Vistas)", f"{vistas/1000000:.2f}M" if vistas else "0")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["ESTRATEGIA", "SEMÁNTICA (NLP)", "DATOS CRUDOS"])

with tab1:
    col_izq, col_der = st.columns([1, 1])
    
    with col_izq:
        st.subheader("Distribución de Polaridad")
        where_sun = build_where_clause(base_conditions)
        sun_query = f"""
        MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
        {where_sun}
        RETURN c.nombre as Canal, v.titulo as Video, count(r) as Comentarios, avg(r.sentimiento) as Score
        """
        df_sun = pd.DataFrame(run_query(sun_query, params))
        
        if not df_sun.empty:
            df_sun['Video'] = df_sun['Video'].apply(lambda x: x[:30] + "..." if len(x) > 30 else x)
            
            fig = px.sunburst(
                df_sun, 
                path=['Canal', 'Video'], 
                values='Comentarios', 
                color='Score', 
                color_continuous_scale='Tealrose', 
                title=""
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#C9D1D9"),
                margin=dict(t=0, l=0, r=0, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_der:
        st.subheader("Ranking de Engagement")
        where_bar = build_where_clause(base_conditions)
        bar_query = f"""
        MATCH (v:Video)-[:PERTENECE_A]->(c:Canal)
        {where_bar}
        RETURN v.titulo as Video, v.num_comments as Comentarios
        ORDER BY Comentarios DESC LIMIT 10
        """
        df_bar = pd.DataFrame(run_query(bar_query, params))
        if not df_bar.empty:
            df_bar['Video_Corto'] = df_bar['Video'].apply(lambda x: x[:40] + "..." if len(x) > 40 else x)
            
            fig_bar = px.bar(
                df_bar, 
                x='Comentarios', 
                y='Video_Corto', 
                orientation='h',
                text='Comentarios',
                color='Comentarios',
                color_continuous_scale='Blues'
            )
            fig_bar.update_layout(
                plot_bgcolor='rgba(0,0,0,0)', 
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#C9D1D9"),
                yaxis=dict(title=None),
                xaxis=dict(showgrid=False),
                margin=dict(l=150) 
            )
            st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    st.subheader("Análisis de Discurso")
    
    where_txt = build_where_clause(base_conditions)
    text_query = f"""
    MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
    {where_txt}
    RETURN r.texto as texto LIMIT 500
    """
    texts = run_query(text_query, params)
    full_text = " ".join([t['texto'] for t in texts])
    
    if full_text:
        wordcloud = WordCloud(
            width=1000, height=300, 
            background_color='#0E1117', 
            colormap='GnBu', 
            max_font_size=100
        ).generate(full_text)
        
        plt.figure(figsize=(12, 4), facecolor='#0E1117')
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis("off")
        st.pyplot(plt)
    
    st.markdown("---")
    
    col_neg, col_pos = st.columns(2)
    
    where_haters = build_where_clause(base_conditions, "r.sentimiento < -0.3")
    where_fans = build_where_clause(base_conditions, "r.sentimiento > 0.6")
    
    with col_neg:
        st.markdown("### 📉 Comentarios Críticos")
        hater_query = f"""
        MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
        {where_haters}
        RETURN u.nombre as Usuario, r.texto as Comentario, r.sentimiento as Score
        ORDER BY Score ASC LIMIT 5
        """
        st.dataframe(pd.DataFrame(run_query(hater_query, params)), hide_index=True)

    with col_pos:
        st.markdown("### 📈 Comentarios Positivos")
        fan_query = f"""
        MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
        {where_fans}
        RETURN u.nombre as Usuario, r.texto as Comentario, r.sentimiento as Score
        ORDER BY Score DESC LIMIT 5
        """
        st.dataframe(pd.DataFrame(run_query(fan_query, params)), hide_index=True)

with tab3:
    col_header, col_control = st.columns([3, 1])
    
    with col_header:
        st.subheader("Explorador de Datos Crudos")
        st.markdown("Tabla detallada de registros para validación de calidad del dato.")
        
    with col_control:
        rows_to_show = st.number_input(
            "Registros a mostrar:", 
            min_value=10, 
            max_value=5000, 
            value=100, 
            step=50,
            help="Aumentar este número puede impactar en el rendimiento"
        )

    where_raw = build_where_clause(base_conditions)
    
    raw_query = f"""
    MATCH (c:Canal)<-[:PERTENECE_A]-(v:Video)<-[r:COMENTO_EN]-(u:Usuario)
    {where_raw}
    RETURN 
        c.nombre as Canal, 
        v.titulo as Video, 
        u.nombre as Usuario, 
        r.texto as Comentario, 
        r.sentimiento as Sentimiento
    ORDER BY v.titulo DESC
    LIMIT {rows_to_show}
    """
    st.dataframe(pd.DataFrame(run_query(raw_query, params)))