"""
🛡️ Proyecto M3 - Opción B: Reclamo de Seguro
Streamlit Dashboard con Diagrama Visual Interactivo

Ejecutar con: streamlit run app_streamlit.py
"""

import streamlit as st
import uuid
import time
from datetime import datetime
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


# ============================================================
# CONFIGURACIÓN DE PÁGINA
# ============================================================
st.set_page_config(
    page_title="Reclamo de Seguro - LangGraph",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CSS PERSONALIZADO
# ============================================================
st.markdown("""
<style>
    /* Fuentes */
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    /* Ocultar elementos default de Streamlit */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* Tipografía general */
    .main .block-container {
        padding-top: 1.5rem;
        max-width: 1200px;
    }

    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #06b6d4, #10b981);
    }
    .main-header h1 {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.8rem;
        color: #f1f5f9;
        margin: 0 0 4px 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #94a3b8;
        font-size: 0.95rem;
        margin: 0;
    }

    /* Nodos del grafo */
    .graph-container {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }
    .graph-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 1rem;
        color: #e2e8f0;
        margin-bottom: 16px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-size: 0.75rem;
    }

    .node-row {
        display: flex;
        align-items: center;
        gap: 0;
        margin-bottom: 4px;
    }
    .node-box {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 12px 18px;
        border-radius: 10px;
        min-width: 220px;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
    }
    .node-waiting {
        background: #1e293b;
        color: #64748b;
        border: 1px solid #334155;
    }
    .node-running {
        background: linear-gradient(135deg, #854d0e, #a16207);
        color: #fef3c7;
        border: 1px solid #ca8a04;
        box-shadow: 0 0 20px rgba(202, 138, 4, 0.3);
        animation: pulse-run 1.5s ease-in-out infinite;
    }
    .node-success {
        background: linear-gradient(135deg, #064e3b, #065f46);
        color: #a7f3d0;
        border: 1px solid #10b981;
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.2);
    }
    .node-error {
        background: linear-gradient(135deg, #7f1d1d, #991b1b);
        color: #fecaca;
        border: 1px solid #ef4444;
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.3);
    }
    .node-skipped {
        background: #1e293b;
        color: #475569;
        border: 1px dashed #334155;
    }

    @keyframes pulse-run {
        0%, 100% { box-shadow: 0 0 15px rgba(202, 138, 4, 0.2); }
        50% { box-shadow: 0 0 30px rgba(202, 138, 4, 0.5); }
    }

    /* Flechas entre nodos */
    .arrow-down {
        text-align: center;
        color: #475569;
        font-size: 1.2rem;
        margin: 2px 0;
        padding-left: 50px;
    }
    .arrow-active {
        color: #10b981;
    }
    .arrow-branch {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        color: #64748b;
        padding-left: 55px;
        margin: 0;
    }

    /* Panel de log */
    .log-container {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 16px;
        max-height: 400px;
        overflow-y: auto;
    }
    .log-entry {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        padding: 8px 12px;
        margin-bottom: 6px;
        border-radius: 6px;
        border-left: 3px solid;
        line-height: 1.5;
    }
    .log-info {
        background: #0c1a2e;
        border-color: #3b82f6;
        color: #93c5fd;
    }
    .log-success {
        background: #0a1f1a;
        border-color: #10b981;
        color: #6ee7b7;
    }
    .log-error {
        background: #1f0a0a;
        border-color: #ef4444;
        color: #fca5a5;
    }
    .log-warning {
        background: #1a1506;
        border-color: #f59e0b;
        color: #fcd34d;
    }

    /* Tarjetas de estado */
    .state-card {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .state-card h4 {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        color: #e2e8f0;
        font-size: 0.85rem;
        margin: 0 0 12px 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .state-row {
        display: flex;
        justify-content: space-between;
        padding: 6px 0;
        border-bottom: 1px solid #1e293b;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
    }
    .state-label {
        color: #64748b;
    }
    .state-value {
        color: #e2e8f0;
        font-weight: 600;
    }

    /* Métricas */
    .metric-row {
        display: flex;
        gap: 12px;
        margin-bottom: 16px;
    }
    .metric-box {
        flex: 1;
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .metric-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.6rem;
        color: #f1f5f9;
    }
    .metric-label {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.72rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* Botones */
    .stButton > button {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        border-radius: 10px;
        padding: 10px 24px;
        font-size: 0.9rem;
        transition: all 0.2s ease;
        width: 100%;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0f172a;
        border-right: 1px solid #1e293b;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    /* Checkpoint table */
    .checkpoint-item {
        background: #1e293b;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
    }
    .checkpoint-item .cp-step {
        color: #3b82f6;
        font-weight: 700;
    }
    .checkpoint-item .cp-node {
        color: #94a3b8;
    }

    /* Decision badge */
    .decision-badge {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.1rem;
        padding: 12px 24px;
        border-radius: 10px;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    .badge-aprobado {
        background: linear-gradient(135deg, #064e3b, #065f46);
        color: #a7f3d0;
        border: 1px solid #10b981;
    }
    .badge-rechazado {
        background: linear-gradient(135deg, #7f1d1d, #991b1b);
        color: #fecaca;
        border: 1px solid #ef4444;
    }
    .badge-revision {
        background: linear-gradient(135deg, #78350f, #92400e);
        color: #fde68a;
        border: 1px solid #f59e0b;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# DEFINICIÓN DEL ESTADO
# ============================================================
class EstadoReclamo(TypedDict):
    reclamo_id: str
    cliente: str
    poliza: str
    tipo_reclamo: str
    descripcion: str
    poliza_valida: bool
    cobertura: dict
    monto_estimado: float
    decision: str
    errores: list
    eventos: list
    intento_api: int
    simular_fallo: bool


# ============================================================
# NODOS DEL GRAFO
# ============================================================
def recibir_reclamo(state: EstadoReclamo) -> dict:
    reclamo_id = state.get("reclamo_id") or f"REC-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    eventos.append({
        "nodo": "recibir_reclamo",
        "timestamp": timestamp,
        "detalle": f"Reclamo {reclamo_id} recibido de '{state['cliente']}'"
    })
    return {"reclamo_id": reclamo_id, "eventos": eventos, "errores": list(state.get("errores", []))}


def validar_poliza(state: EstadoReclamo) -> dict:
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    polizas_activas = {
        "POL-001": {"cliente": "Juan Pérez", "vigencia": "2027-12-31", "activa": True},
        "POL-002": {"cliente": "María García", "vigencia": "2026-06-30", "activa": True},
        "POL-003": {"cliente": "Carlos López", "vigencia": "2025-01-01", "activa": False},
        "POL-004": {"cliente": "Ana Martínez", "vigencia": "2028-03-15", "activa": True},
    }
    poliza_info = polizas_activas.get(state["poliza"])
    poliza_valida = bool(poliza_info and poliza_info["activa"])
    detalle = f"Póliza {state['poliza']}: {'VÁLIDA ✓' if poliza_valida else 'INVÁLIDA ✗'}"
    eventos.append({"nodo": "validar_poliza", "timestamp": timestamp, "detalle": detalle})
    return {"poliza_valida": poliza_valida, "eventos": eventos}


def validar_cobertura(state: EstadoReclamo) -> dict:
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    errores = list(state.get("errores", []))
    intento = state.get("intento_api", 0) + 1
    simular_fallo = state.get("simular_fallo", True)

    if simular_fallo and intento == 1:
        error_msg = f"Error 503: Servicio no disponible (intento {intento})"
        errores.append({"nodo": "validar_cobertura", "timestamp": timestamp, "error": error_msg, "intento": intento})
        eventos.append({"nodo": "validar_cobertura", "timestamp": timestamp, "detalle": f"FALLO API — {error_msg}"})
        raise Exception(error_msg)

    coberturas = {
        "vehicular": {"cubierto": True, "tipos": ["colisión", "robo", "incendio"], "deducible": 500.0, "limite_cobertura": 50000.0},
        "hogar": {"cubierto": True, "tipos": ["incendio", "inundación", "robo"], "deducible": 1000.0, "limite_cobertura": 200000.0},
        "salud": {"cubierto": True, "tipos": ["hospitalización", "cirugía"], "deducible": 200.0, "limite_cobertura": 100000.0},
        "vida": {"cubierto": True, "tipos": ["fallecimiento", "invalidez"], "deducible": 0.0, "limite_cobertura": 500000.0},
    }
    cobertura = coberturas.get(state["tipo_reclamo"], {"cubierto": False, "deducible": 0, "limite_cobertura": 0})
    eventos.append({"nodo": "validar_cobertura", "timestamp": timestamp, "detalle": f"API OK (intento {intento}). Cubierto: {'SÍ' if cobertura['cubierto'] else 'NO'}"})
    return {"cobertura": cobertura, "eventos": eventos, "errores": errores, "intento_api": intento, "simular_fallo": False}


def estimar_monto(state: EstadoReclamo) -> dict:
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    montos_base = {"vehicular": 8500.0, "hogar": 15000.0, "salud": 3200.0, "vida": 100000.0}
    monto_base = montos_base.get(state["tipo_reclamo"], 0.0)
    deducible = state.get("cobertura", {}).get("deducible", 0.0)
    limite = state.get("cobertura", {}).get("limite_cobertura", 0.0)
    monto_estimado = min(max(0, monto_base - deducible), limite)
    eventos.append({"nodo": "estimar_monto", "timestamp": timestamp, "detalle": f"${monto_base:,.2f} - ${deducible:,.2f} = ${monto_estimado:,.2f}"})
    return {"monto_estimado": monto_estimado, "eventos": eventos}


def decidir(state: EstadoReclamo) -> dict:
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    monto = state.get("monto_estimado", 0)
    if not state.get("poliza_valida", False):
        decision, razon = "rechazado", "Póliza no válida"
    elif not state.get("cobertura", {}).get("cubierto", False):
        decision, razon = "rechazado", "Sin cobertura"
    elif monto > 10000:
        decision, razon = "revision", f"Monto ${monto:,.2f} > $10,000"
    else:
        decision, razon = "aprobado", f"Criterios cumplidos. Monto: ${monto:,.2f}"
    eventos.append({"nodo": "decidir", "timestamp": timestamp, "detalle": f"{decision.upper()} — {razon}"})
    return {"decision": decision, "eventos": eventos}


def verificar_poliza_valida(state: EstadoReclamo) -> str:
    return "validar_cobertura" if state.get("poliza_valida", False) else "decidir"


# ============================================================
# CONSTRUIR GRAFO
# ============================================================
@st.cache_resource
def construir_grafo():
    builder = StateGraph(EstadoReclamo)
    builder.add_node("recibir_reclamo", recibir_reclamo)
    builder.add_node("validar_poliza", validar_poliza)
    builder.add_node("validar_cobertura", validar_cobertura)
    builder.add_node("estimar_monto", estimar_monto)
    builder.add_node("decidir", decidir)
    builder.set_entry_point("recibir_reclamo")
    builder.add_edge("recibir_reclamo", "validar_poliza")
    builder.add_conditional_edges("validar_poliza", verificar_poliza_valida, {
        "validar_cobertura": "validar_cobertura",
        "decidir": "decidir",
    })
    builder.add_edge("validar_cobertura", "estimar_monto")
    builder.add_edge("estimar_monto", "decidir")
    builder.add_edge("decidir", END)
    checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=checkpointer)
    return graph, checkpointer


# ============================================================
# FUNCIONES DE RENDERIZADO
# ============================================================
NODOS_ORDEN = ["recibir_reclamo", "validar_poliza", "validar_cobertura", "estimar_monto", "decidir"]
NODOS_LABELS = {
    "recibir_reclamo": "📋 Recibir Reclamo",
    "validar_poliza": "🔍 Validar Póliza",
    "validar_cobertura": "🌐 Validar Cobertura (API)",
    "estimar_monto": "💰 Estimar Monto",
    "decidir": "⚖️ Decidir",
}


def render_grafo(node_states: dict):
    """Renderiza el diagrama del grafo con estados visuales."""
    html = '<div class="graph-container"><div class="graph-title">⬡ Flujo del Grafo</div>'

    for i, nodo in enumerate(NODOS_ORDEN):
        status = node_states.get(nodo, "waiting")
        css_class = f"node-{status}"
        label = NODOS_LABELS[nodo]

        # Indicador de estado
        if status == "running":
            icon = "⟳"
        elif status == "success":
            icon = "✓"
        elif status == "error":
            icon = "✗"
        elif status == "skipped":
            icon = "—"
        else:
            icon = "○"

        html += f'<div class="node-row"><div class="node-box {css_class}">{icon}  {label}</div></div>'

        # Flecha entre nodos
        if i < len(NODOS_ORDEN) - 1:
            arrow_class = "arrow-active" if status == "success" else ""
            html += f'<div class="arrow-down {arrow_class}">│</div>'

            # Mostrar bifurcación condicional después de validar_poliza
            if nodo == "validar_poliza" and status == "success":
                poliza_ok = node_states.get("validar_cobertura", "waiting") != "skipped"
                if poliza_ok:
                    html += '<div class="arrow-branch">└─ póliza válida → continuar</div>'
                else:
                    html += '<div class="arrow-branch">└─ póliza inválida → saltar a decidir</div>'

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_log(logs: list):
    """Renderiza el log de eventos en tiempo real."""
    html = '<div class="log-container">'
    for log in logs:
        css_class = f"log-{log['type']}"
        html += f'<div class="log-entry {css_class}">{log["icon"]} {log["msg"]}</div>'
    if not logs:
        html += '<div class="log-entry log-info">Esperando ejecución...</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_state_card(state: dict):
    """Renderiza la tarjeta de estado del reclamo."""
    decision = state.get("decision", "—")
    badge_class = f"badge-{decision}" if decision in ["aprobado", "rechazado", "revision"] else ""

    if decision and decision != "—" and badge_class:
        st.markdown(f'<div class="decision-badge {badge_class}">Decisión: {decision}</div>', unsafe_allow_html=True)
        st.markdown("")

    fields = [
        ("Reclamo ID", state.get("reclamo_id", "—")),
        ("Cliente", state.get("cliente", "—")),
        ("Póliza", state.get("poliza", "—")),
        ("Tipo", state.get("tipo_reclamo", "—")),
        ("Póliza válida", "✅ Sí" if state.get("poliza_valida") else ("❌ No" if state.get("poliza_valida") is not None and state.get("reclamo_id") else "—")),
        ("Cobertura", "✅ Sí" if state.get("cobertura", {}).get("cubierto") else ("❌ No" if state.get("cobertura") else "—")),
        ("Monto estimado", f"${state.get('monto_estimado', 0):,.2f}" if state.get("monto_estimado") else "—"),
        ("Errores", str(len(state.get("errores", [])))),
    ]

    html = '<div class="state-card"><h4>📊 Estado del Reclamo</h4>'
    for label, value in fields:
        html += f'<div class="state-row"><span class="state-label">{label}</span><span class="state-value">{value}</span></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_eventos(eventos: list):
    """Renderiza la trazabilidad de eventos."""
    if not eventos:
        return
    html = '<div class="state-card"><h4>📝 Trazabilidad</h4>'
    for ev in eventos:
        html += f'<div class="state-row"><span class="state-label">{ev["nodo"]}</span><span class="state-value">{ev["detalle"][:60]}</span></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_checkpoints_panel(checkpoints_list: list):
    """Renderiza la lista de checkpoints."""
    if not checkpoints_list:
        return
    html = '<div class="state-card"><h4>💾 Checkpoints</h4>'
    for cp in checkpoints_list[:6]:
        meta = cp.metadata or {}
        step = meta.get("step", "?")
        source = meta.get("source", "?")
        html += f'<div class="checkpoint-item"><span class="cp-step">Step {step}</span> · <span class="cp-node">{source}</span></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# ============================================================
# INICIALIZAR SESSION STATE
# ============================================================
if "fase" not in st.session_state:
    st.session_state.fase = "inicio"  # inicio, ejecutando, fallo, replay, completado
if "node_states" not in st.session_state:
    st.session_state.node_states = {n: "waiting" for n in NODOS_ORDEN}
if "logs" not in st.session_state:
    st.session_state.logs = []
if "current_state" not in st.session_state:
    st.session_state.current_state = {}
if "config" not in st.session_state:
    st.session_state.config = None
if "checkpoints_data" not in st.session_state:
    st.session_state.checkpoints_data = []
if "datos_reclamo" not in st.session_state:
    st.session_state.datos_reclamo = {}


def add_log(msg, log_type="info", icon="▸"):
    st.session_state.logs.append({"msg": msg, "type": log_type, "icon": icon})


def reset_all():
    st.session_state.fase = "inicio"
    st.session_state.node_states = {n: "waiting" for n in NODOS_ORDEN}
    st.session_state.logs = []
    st.session_state.current_state = {}
    st.session_state.config = None
    st.session_state.checkpoints_data = []
    st.session_state.datos_reclamo = {}


# ============================================================
# HEADER
# ============================================================
st.markdown("""
<div class="main-header">
    <h1>🛡️ Reclamo de Seguro — LangGraph</h1>
    <p>Proyecto M3 · Persistencia, Checkpointing y Replay · Opción B</p>
</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR: Configuración
# ============================================================
with st.sidebar:
    st.markdown("### ⚙️ Configuración del Reclamo")
    st.markdown("---")

    cliente = st.selectbox("👤 Cliente", ["Juan Pérez", "María García", "Carlos López", "Ana Martínez"])

    cliente_poliza = {
        "Juan Pérez": "POL-001",
        "María García": "POL-002",
        "Carlos López": "POL-003",
        "Ana Martínez": "POL-004",
    }
    poliza = cliente_poliza[cliente]
    poliza_status = "🔴 Inactiva" if poliza == "POL-003" else "🟢 Activa"
    st.markdown(f"**Póliza:** `{poliza}` {poliza_status}")

    tipo_reclamo = st.selectbox("📂 Tipo de reclamo", ["vehicular", "hogar", "salud", "vida"])

    descripcion = st.text_area("📝 Descripción", value="Colisión en intersección. Daño en panel frontal y faro izquierdo.", height=80)

    simular_fallo = st.checkbox("⚡ Simular fallo de API", value=True, help="Activa la simulación de fallo en la API externa de cobertura")

    st.markdown("---")

    # Botones de acción
    fase = st.session_state.fase

    if fase == "inicio":
        if st.button("▶️ Ejecutar Reclamo", type="primary", use_container_width=True):
            st.session_state.fase = "ejecutando"
            st.session_state.datos_reclamo = {
                "reclamo_id": "",
                "cliente": cliente,
                "poliza": poliza,
                "tipo_reclamo": tipo_reclamo,
                "descripcion": descripcion,
                "poliza_valida": False,
                "cobertura": {},
                "monto_estimado": 0.0,
                "decision": "",
                "errores": [],
                "eventos": [],
                "intento_api": 0,
                "simular_fallo": simular_fallo,
            }
            st.rerun()

    elif fase == "fallo":
        st.warning("⚠️ Flujo detenido por fallo de API")
        if st.button("🔄 Replay desde Checkpoint", type="primary", use_container_width=True):
            st.session_state.fase = "replay"
            st.rerun()

    elif fase == "completado":
        st.success("✅ Flujo completado")

    if fase != "inicio":
        if st.button("🗑️ Reiniciar Demo", use_container_width=True):
            reset_all()
            st.rerun()

    st.markdown("---")
    # Estado y checkpoints en sidebar
    render_state_card(st.session_state.current_state)
    render_checkpoints_panel(st.session_state.checkpoints_data)


# ============================================================
# ÁREA PRINCIPAL
# ============================================================
col_graph, col_log = st.columns([1, 1], gap="large")

with col_graph:
    st.markdown("#### Diagrama del Grafo")
    graph_placeholder = st.empty()

with col_log:
    st.markdown("#### Log de Ejecución en Vivo")
    log_placeholder = st.empty()


def update_ui():
    with graph_placeholder:
        render_grafo(st.session_state.node_states)
    with log_placeholder:
        render_log(st.session_state.logs)


# ============================================================
# EJECUCIÓN DEL FLUJO
# ============================================================
if st.session_state.fase == "ejecutando":
    graph, checkpointer = construir_grafo()
    datos = st.session_state.datos_reclamo
    thread_id = f"thread-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": thread_id}}
    st.session_state.config = config

    add_log(f"Iniciando flujo · Thread: {thread_id}", "info", "🧵")
    add_log(f"Cliente: {datos['cliente']} · Póliza: {datos['poliza']}", "info", "📋")
    update_ui()
    time.sleep(0.8)

    # --- Nodo 1: Recibir reclamo ---
    st.session_state.node_states["recibir_reclamo"] = "running"
    add_log("Ejecutando: recibir_reclamo...", "warning", "⟳")
    update_ui()
    time.sleep(1.0)

    # Ejecutar paso a paso usando stream
    try:
        # Ejecutar el grafo completo pero manejar el fallo
        resultado = None
        fallo = False

        # Usar invoke con manejo de error
        try:
            resultado = graph.invoke(datos, config)
        except Exception as e:
            fallo = True
            error_msg = str(e)

        if fallo:
            # Determinar hasta dónde llegó
            checkpoint_state = graph.get_state(config)
            state_values = checkpoint_state.values
            st.session_state.current_state = dict(state_values)

            # Marcar nodos según el progreso
            st.session_state.node_states["recibir_reclamo"] = "success"
            add_log(f"✓ Reclamo registrado: {state_values.get('reclamo_id', 'N/A')}", "success", "✓")
            update_ui()
            time.sleep(0.8)

            st.session_state.node_states["validar_poliza"] = "success"
            poliza_ok = state_values.get("poliza_valida", False)
            add_log(f"✓ Póliza {'VÁLIDA' if poliza_ok else 'INVÁLIDA'}", "success" if poliza_ok else "error", "✓" if poliza_ok else "✗")
            update_ui()
            time.sleep(0.8)

            if poliza_ok:
                st.session_state.node_states["validar_cobertura"] = "running"
                add_log("Ejecutando: validar_cobertura (API externa)...", "warning", "⟳")
                update_ui()
                time.sleep(1.2)

                st.session_state.node_states["validar_cobertura"] = "error"
                add_log(f"✗ FALLO: {error_msg}", "error", "✗")
                add_log("Estado guardado en checkpoint", "warning", "💾")
                add_log("Se requiere REPLAY para continuar", "warning", "⚠️")
                update_ui()
                time.sleep(0.5)
            else:
                st.session_state.node_states["validar_cobertura"] = "skipped"
                st.session_state.node_states["estimar_monto"] = "skipped"

            # Guardar checkpoints
            st.session_state.checkpoints_data = list(checkpointer.list(config))
            st.session_state.fase = "fallo"
            update_ui()
            st.rerun()

        else:
            # Ejecución sin fallos
            st.session_state.current_state = dict(resultado)

            st.session_state.node_states["recibir_reclamo"] = "success"
            add_log(f"✓ Reclamo registrado: {resultado.get('reclamo_id', 'N/A')}", "success", "✓")
            update_ui()
            time.sleep(0.8)

            st.session_state.node_states["validar_poliza"] = "success"
            poliza_ok = resultado.get("poliza_valida", False)
            add_log(f"✓ Póliza {'VÁLIDA' if poliza_ok else 'INVÁLIDA'}", "success" if poliza_ok else "error", "✓" if poliza_ok else "✗")
            update_ui()
            time.sleep(0.8)

            if poliza_ok:
                st.session_state.node_states["validar_cobertura"] = "success"
                add_log("✓ API de cobertura respondió OK", "success", "✓")
                update_ui()
                time.sleep(0.8)

                st.session_state.node_states["estimar_monto"] = "success"
                add_log(f"✓ Monto estimado: ${resultado.get('monto_estimado', 0):,.2f}", "success", "✓")
                update_ui()
                time.sleep(0.8)
            else:
                st.session_state.node_states["validar_cobertura"] = "skipped"
                st.session_state.node_states["estimar_monto"] = "skipped"
                add_log("Saltando nodos (póliza inválida)", "warning", "—")
                update_ui()
                time.sleep(0.5)

            st.session_state.node_states["decidir"] = "success"
            decision = resultado.get("decision", "—")
            add_log(f"✓ Decisión: {decision.upper()}", "success", "⚖️")
            update_ui()
            time.sleep(0.5)

            st.session_state.checkpoints_data = list(checkpointer.list(config))
            st.session_state.fase = "completado"
            add_log("Flujo completado exitosamente", "success", "🎉")
            update_ui()
            st.rerun()

    except Exception as e:
        add_log(f"Error inesperado: {str(e)}", "error", "💥")
        update_ui()


elif st.session_state.fase == "replay":
    graph, checkpointer = construir_grafo()
    config = st.session_state.config

    add_log("", "info", "")
    add_log("═══ INICIANDO REPLAY ═══", "info", "🔄")
    add_log("Los nodos previos NO se repiten", "info", "ℹ️")
    update_ui()
    time.sleep(1.0)

    # Actualizar estado para que API funcione
    graph.update_state(config, {"simular_fallo": False, "intento_api": 1})
    add_log("Estado actualizado: simular_fallo=False", "info", "🔧")
    update_ui()
    time.sleep(0.8)

    # Marcar cobertura como running
    st.session_state.node_states["validar_cobertura"] = "running"
    add_log("Reintentando: validar_cobertura (API)...", "warning", "⟳")
    update_ui()
    time.sleep(1.2)

    # Ejecutar replay
    try:
        resultado = graph.invoke(None, config)
        st.session_state.current_state = dict(resultado)

        st.session_state.node_states["validar_cobertura"] = "success"
        add_log("✓ API respondió exitosamente (intento #2)", "success", "✓")
        update_ui()
        time.sleep(0.8)

        st.session_state.node_states["estimar_monto"] = "success"
        add_log(f"✓ Monto estimado: ${resultado.get('monto_estimado', 0):,.2f}", "success", "✓")
        update_ui()
        time.sleep(0.8)

        st.session_state.node_states["decidir"] = "success"
        decision = resultado.get("decision", "—")
        add_log(f"✓ Decisión: {decision.upper()}", "success", "⚖️")
        update_ui()
        time.sleep(0.5)

        st.session_state.checkpoints_data = list(checkpointer.list(config))
        st.session_state.fase = "completado"
        add_log("REPLAY completado exitosamente", "success", "🎉")
        add_log("Nodos recibir_reclamo y validar_poliza NO se repitieron", "success", "✓")
        update_ui()
        st.rerun()

    except Exception as e:
        add_log(f"Error en replay: {str(e)}", "error", "💥")
        update_ui()

else:
    update_ui()


# ============================================================
# SECCIÓN INFERIOR: Trazabilidad y métricas
# ============================================================
if st.session_state.current_state.get("eventos"):
    st.markdown("---")

    col_ev, col_met = st.columns([2, 1])

    with col_ev:
        render_eventos(st.session_state.current_state.get("eventos", []))

    with col_met:
        state = st.session_state.current_state
        nodos_ok = sum(1 for v in st.session_state.node_states.values() if v == "success")
        nodos_err = sum(1 for v in st.session_state.node_states.values() if v == "error")

        html = f"""
        <div class="metric-row">
            <div class="metric-box">
                <div class="metric-value" style="color: #10b981;">{nodos_ok}</div>
                <div class="metric-label">Nodos OK</div>
            </div>
            <div class="metric-box">
                <div class="metric-value" style="color: #ef4444;">{nodos_err}</div>
                <div class="metric-label">Errores</div>
            </div>
            <div class="metric-box">
                <div class="metric-value" style="color: #3b82f6;">{len(st.session_state.checkpoints_data)}</div>
                <div class="metric-label">Checkpoints</div>
            </div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)

        if state.get("errores"):
            st.markdown('<div class="state-card"><h4>⚠️ Errores Registrados</h4>', unsafe_allow_html=True)
            for err in state["errores"]:
                st.markdown(f'<div class="log-entry log-error">Intento {err["intento"]}: {err["error"]}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
