import streamlit as st
import os
import time
from google.genai import Client

# 1. Configuración de página
st.set_page_config(page_title="IA+ITD Hub | Consultoría Real", layout="wide")

# 2. CONEXIÓN A GEMINI (Modo Seguro para la Nube - Lee desde la caja fuerte)
if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
else:
    st.error("⚠️ No se encontró la API Key en la caja fuerte de Streamlit (st.secrets).")
    st.stop()

client = Client()

# 3. ESCÁNER AUTOMÁTICO DE MODELO
@st.cache_resource
def encontrar_modelo_funcional():
    try:
        todos_los_modelos = [m.name for m in client.models.list()]
        for modelo in todos_los_modelos:
            nombre = modelo.replace('models/', '')
            if 'gemini' in nombre.lower() and 'embed' not in nombre.lower() and 'aqa' not in nombre.lower():
                try:
                    client.models.generate_content(model=nombre, contents="hola")
                    return nombre
                except Exception:
                    continue
    except Exception:
        pass
    return 'gemini-1.5-flash'

MODELO_ACTIVO = encontrar_modelo_funcional()

# 4. FUNCIÓN DEL AGENTE CON SISTEMA DE RELEVOS (Cero Errores 429)
def consultar_agente(rol, especialidad, contexto_cliente):
    motores_relevo = [MODELO_ACTIVO, 'gemini-2.5-flash', 'gemini-1.5-flash', 'gemini-2.0-flash', 'gemini-1.5-pro']
    motores_relevo = list(dict.fromkeys(motores_relevo))
    
    prompt = f"""
    Actúa como un Consultor Senior Executive y {rol} en una firma boutique de Innovación y Transformación Digital.
    Estás analizando el siguiente caso real de un cliente para presentar una propuesta de valor implacable, accionable y orientada a resultados comerciales medibles.
    
    CASO DEL CLIENTE Y OBJETIVOS:
    {contexto_cliente}
    
    INSTRUCCIONES DE EJECUCIÓN (Área de especialidad: {especialidad}):
    No des saludos generales ni introducciones vacías. Ve directo al grano con terminología técnica de alto nivel, clara y persuasiva para un decisor comercial.
    
    ESTRUCTURA TU RESPUESTA EXACTAMENTE EN ESTOS 3 PUNTOS:
    1. 🔍 Diagnóstico Crítico: Identifica el principal cuello de botella o brecha digital según tu especialidad.
    2. 🚀 Plan de Acción (90 días): Define 2 o 3 acciones concretas y modernas para lograr la meta sin disparar costos fijos.
    3. 📊 KPI de Control: Indica qué métrica exacta se debe medir para evaluar el éxito comercial y retorno (ROAS/ROI).
    """
    
    for motor in motores_relevo:
        try:
            response = client.models.generate_content(
                model=motor,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            error_str = str(e)
            if '429' in error_str or '404' in error_str or 'RESOURCE_EXHAUSTED' in error_str:
                continue
            else:
                return f"⚠️ Error en {rol}: {error_str}"
                
    return f"⚠️ Todos los motores gratuitos están temporalmente al límite de cuota para {rol}. Por favor, espera 1 minuto."

# 5. CSS Estilo Cyber-Tech intacto
st.markdown("""
    <style>
    .stApp { background-color: #0b0e14 !important; }
    [data-testid="stSidebar"] { 
        background-color: #0f172a !important; 
        border-right: 1px solid #1e293b; 
    }
    h1, h2, h3, h4, p, label, span { color: #ffffff !important; }
    
    .sidebar-agent { 
        background: #1e293b; 
        color: #38bdf8 !important; 
        padding: 12px 15px; 
        margin-bottom: 10px; 
        border-radius: 8px; 
        border-left: 4px solid #38bdf8; 
        font-weight: 600;
        font-size: 14px;
    }
    
    div.stButton > button {
        background: linear-gradient(90deg, #6366f1, #9333ea) !important;
        color: #ffffff !important;
        font-weight: bold !important;
        border: none !important;
        padding: 12px 24px !important;
        border-radius: 10px !important;
        width: 100%;
        font-size: 16px !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }
    div.stButton > button:hover {
        background: linear-gradient(90deg, #4f46e5, #7e22ce) !important;
        transform: scale(1.01);
    }
    
    .banner { 
        background: linear-gradient(135deg, #3b82f6, #8b5cf6); 
        padding: 30px; 
        border-radius: 15px; 
        text-align: center; 
        margin-bottom: 25px; 
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }
    
    .result-card {
        background: #161b22;
        border: 1px solid #30363d;
        border-top: 4px solid #8b5cf6;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 15px;
        height: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# 6. Control de Estado Limpio
if 'paso_validado' not in st.session_state:
    st.session_state.paso_validado = False
if 'agentes_ejecutados' not in st.session_state:
    st.session_state.agentes_ejecutados = False
if 'resultados_ia' not in st.session_state:
    st.session_state.resultados_ia = {}

# 7. BARRA LATERAL (Sidebar)
with st.sidebar:
    logo_cargado = False
    for archivo in os.listdir("."):
        if archivo.lower().startswith("logo"):
            st.image(archivo, width=160)
            logo_cargado = True
            break
    if not logo_cargado:
        st.write("🏢 **IA + ITD HUB**")
        
    st.markdown("---")
    st.write("### 🤖 Agentes Activos (IA)")
    st.markdown('<div class="sidebar-agent">🔍 Analista SEO Técnico</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-agent">✍️ Redactor de Contenidos</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-agent">⚙️ Estratega Operativo</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-agent">📈 ROI Analyst</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.caption(f"🟢 Motor activo: `{MODELO_ACTIVO}` + Relevos")
    
    if st.button("🔄 Nueva Consulta / Limpiar"):
        st.session_state.paso_validado = False
        st.session_state.agentes_ejecutados = False
        st.session_state.resultados_ia = {}
        if "caja_desafio" in st.session_state:
            st.session_state["caja_desafio"] = ""
        st.rerun()

# 8. CONTENIDO PRINCIPAL
st.markdown('<div class="banner"><h1>Hub de Inteligencia Artificial Avanzada</h1><p>Consultoría Estratégica en Innovación y Transformación Digital</p></div>', unsafe_allow_html=True)

st.write("### 🧐 Diagnóstico Inicial de la Empresa")

brief_input = st.text_area(
    "Ingresa el desafío estratégico, rubro y los KPIs del cliente:", 
    placeholder="Escribe aquí el rubro, objetivos comerciales y el desafío de transformación digital del cliente...",
    height=120,
    key="caja_desafio"
)

# PASO 1: VALIDAR
if not st.session_state.paso_validado:
    if st.button("🚀 INICIAR CONSULTORÍA"):
        if brief_input.strip() == "":
            st.warning("⚠️ Por favor, ingresa un diagnóstico o desafío antes de iniciar.")
        else:
            st.session_state.paso_validado = True
            st.rerun()

# PASO 2: ACTIVAR AGENTES IA CON SISTEMA DE RELEVOS
if st.session_state.paso_validado:
    st.success("✔ Estrategia validada correctamente. El equipo multidisciplinario está listo para procesar la información.")
    
    if not st.session_state.agentes_ejecutados:
        st.write("Pulsa el botón inferior para activar el análisis estratégico inteligente:")
        if st.button("🤖 EJECUTAR ANÁLISIS EN TIEMPO REAL"):
            with st.spinner("🤖 Los 4 agentes están analizando en secuencia (con relevo automático contra bloqueos)..."):
                st.session_state.resultados_ia["seo"] = consultar_agente("Analista SEO Técnico", "Arquitectura Web, Embudos de Conversión y SEO Local B2B", brief_input)
                time.sleep(2)
                st.session_state.resultados_ia["operativo"] = consultar_agente("Estratega Operativo y de Innovación", "Procesos, CRM, Automatización con IA y Escalabilidad", brief_input)
                time.sleep(2)
                st.session_state.resultados_ia["contenido"] = consultar_agente("Redactor de Contenidos & Estratega de Marca", "Copywriting estratégico, Propuesta de Valor y Narrativa digital", brief_input)
                time.sleep(2)
                st.session_state.resultados_ia["roi"] = consultar_agente("ROI Analyst & Director Financiero", "Viabilidad de crecimiento, Optimización de Conversión (CRO) y ROAS", brief_input)
                
            st.session_state.agentes_ejecutados = True
            st.rerun()

# PASO 3: MOSTRAR RESULTADOS REALES DE LA IA
if st.session_state.agentes_ejecutados:
    st.markdown("---")
    st.write("### ⚡ Plan de Acción Multidisciplinario (Generado con IA)")
        
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div class="result-card">
            <h3 style="color: #38bdf8 !important;">🔍 Analista SEO Técnico</h3>
            <div style="font-size: 0.95em; line-height: 1.6;">{st.session_state.resultados_ia.get("seo", "")}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="result-card">
            <h3 style="color: #a855f7 !important;">⚙️ Estratega Operativo</h3>
            <div style="font-size: 0.95em; line-height: 1.6;">{st.session_state.resultados_ia.get("operativo", "")}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="result-card">
            <h3 style="color: #34d399 !important;">✍️ Redactor de Contenidos</h3>
            <div style="font-size: 0.95em; line-height: 1.6;">{st.session_state.resultados_ia.get("contenido", "")}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="result-card">
            <h3 style="color: #f43f5e !important;">📈 ROI Analyst</h3>
            <div style="font-size: 0.95em; line-height: 1.6;">{st.session_state.resultados_ia.get("roi", "")}</div>
        </div>
        """, unsafe_allow_html=True)