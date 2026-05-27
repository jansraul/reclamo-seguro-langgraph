"""
Proyecto M3 - Opción B: Reclamo de Seguro
LangGraph: Persistencia, Checkpointing y Replay

Este módulo implementa un grafo de LangGraph que modela el proceso de
gestión de reclamos de seguros. Demuestra:
- Estado tipado con TypedDict
- Nodos con responsabilidades separadas
- Checkpoints para persistencia
- Replay cuando una API externa falla
"""

import uuid
from datetime import datetime
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


# ============================================================
# 1. DEFINICIÓN DEL ESTADO
# ============================================================

class EstadoReclamo(TypedDict):
    """Estado del proceso de reclamo de seguro.
    
    Campos:
        reclamo_id: Identificador único del reclamo.
        cliente: Nombre del cliente que presenta el reclamo.
        poliza: Número de póliza del cliente.
        tipo_reclamo: Tipo de siniestro (vehicular, hogar, salud, vida).
        descripcion: Descripción del incidente reportado.
        poliza_valida: Resultado de la validación de póliza.
        cobertura: Resultado de la validación de cobertura.
        monto_estimado: Monto estimado para el reclamo.
        decision: Decisión final (aprobado, revision, rechazado).
        errores: Lista de errores ocurridos durante el proceso.
        eventos: Lista de eventos para trazabilidad del flujo.
        intento_api: Número de intento de llamada a API externa.
        simular_fallo: Flag para simular fallo de API externa.
    """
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
# 2. DEFINICIÓN DE NODOS
# ============================================================

def recibir_reclamo(state: EstadoReclamo) -> dict:
    """Nodo 1: Recibe y registra el reclamo inicial.
    
    Responsabilidad: Asignar un ID único al reclamo y registrar
    el evento de recepción con timestamp.
    """
    reclamo_id = state.get("reclamo_id") or f"REC-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now().isoformat()
    
    eventos = list(state.get("eventos", []))
    eventos.append({
        "nodo": "recibir_reclamo",
        "timestamp": timestamp,
        "detalle": f"Reclamo {reclamo_id} recibido de cliente '{state['cliente']}'"
    })
    
    print(f"\n{'='*60}")
    print(f"📋 RECLAMO RECIBIDO")
    print(f"   ID: {reclamo_id}")
    print(f"   Cliente: {state['cliente']}")
    print(f"   Póliza: {state['poliza']}")
    print(f"   Tipo: {state['tipo_reclamo']}")
    print(f"   Descripción: {state['descripcion']}")
    print(f"{'='*60}")
    
    return {
        "reclamo_id": reclamo_id,
        "eventos": eventos,
        "errores": list(state.get("errores", [])),
    }


def validar_poliza(state: EstadoReclamo) -> dict:
    """Nodo 2: Valida que la póliza del cliente esté activa y vigente.
    
    Responsabilidad: Verificar que el número de póliza exista,
    esté activo y corresponda al cliente. Simula una consulta
    a base de datos interna.
    """
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    
    # Simulación de base de datos de pólizas
    polizas_activas = {
        "POL-001": {"cliente": "Juan Pérez", "tipo": "vehicular", "vigencia": "2027-12-31", "activa": True},
        "POL-002": {"cliente": "María García", "tipo": "hogar", "vigencia": "2026-06-30", "activa": True},
        "POL-003": {"cliente": "Carlos López", "tipo": "salud", "vigencia": "2025-01-01", "activa": False},
        "POL-004": {"cliente": "Ana Martínez", "tipo": "vida", "vigencia": "2028-03-15", "activa": True},
    }
    
    poliza_info = polizas_activas.get(state["poliza"])
    poliza_valida = False
    
    if poliza_info and poliza_info["activa"]:
        poliza_valida = True
        detalle = f"Póliza {state['poliza']} válida y activa. Vigencia: {poliza_info['vigencia']}"
    elif poliza_info and not poliza_info["activa"]:
        detalle = f"Póliza {state['poliza']} encontrada pero INACTIVA"
    else:
        detalle = f"Póliza {state['poliza']} NO encontrada en el sistema"
    
    eventos.append({
        "nodo": "validar_poliza",
        "timestamp": timestamp,
        "detalle": detalle
    })
    
    estado_texto = "✅ VÁLIDA" if poliza_valida else "❌ INVÁLIDA"
    print(f"\n🔍 VALIDACIÓN DE PÓLIZA: {estado_texto}")
    print(f"   {detalle}")
    
    return {
        "poliza_valida": poliza_valida,
        "eventos": eventos,
    }


def validar_cobertura(state: EstadoReclamo) -> dict:
    """Nodo 3: Valida la cobertura del reclamo contra la API externa.
    
    Responsabilidad: Consultar una API externa para verificar que
    el tipo de siniestro está cubierto por la póliza. Este nodo
    simula un fallo de API en el primer intento para demostrar
    la capacidad de REPLAY.
    
    CHECKPOINT RECOMENDADO: Antes de este nodo, ya que aquí
    puede ocurrir el fallo de API externa que requiere replay.
    """
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    errores = list(state.get("errores", []))
    intento = state.get("intento_api", 0) + 1
    simular_fallo = state.get("simular_fallo", True)
    
    print(f"\n🌐 CONSULTANDO API EXTERNA DE COBERTURA (Intento #{intento})...")
    
    # --- SIMULACIÓN DE FALLO DE API EXTERNA ---
    if simular_fallo and intento == 1:
        error_msg = f"Error 503: Servicio de verificación de cobertura no disponible (intento {intento})"
        errores.append({
            "nodo": "validar_cobertura",
            "timestamp": timestamp,
            "error": error_msg,
            "intento": intento
        })
        eventos.append({
            "nodo": "validar_cobertura",
            "timestamp": timestamp,
            "detalle": f"FALLO API EXTERNA - {error_msg}"
        })
        
        print(f"   ❌ FALLO: {error_msg}")
        print(f"   ⚠️  Se requiere REPLAY desde el último checkpoint")
        
        # Lanzar excepción para que el flujo se detenga
        # y se pueda hacer replay desde el checkpoint
        raise Exception(error_msg)
    
    # --- LLAMADA EXITOSA (segundo intento o sin simulación) ---
    coberturas_disponibles = {
        "vehicular": {
            "cubierto": True,
            "tipos_cubiertos": ["colisión", "robo", "daño por terceros", "incendio"],
            "deducible": 500.0,
            "limite_cobertura": 50000.0
        },
        "hogar": {
            "cubierto": True,
            "tipos_cubiertos": ["incendio", "inundación", "robo", "daño estructural"],
            "deducible": 1000.0,
            "limite_cobertura": 200000.0
        },
        "salud": {
            "cubierto": True,
            "tipos_cubiertos": ["hospitalización", "cirugía", "consulta", "emergencia"],
            "deducible": 200.0,
            "limite_cobertura": 100000.0
        },
        "vida": {
            "cubierto": True,
            "tipos_cubiertos": ["fallecimiento", "invalidez total"],
            "deducible": 0.0,
            "limite_cobertura": 500000.0
        }
    }
    
    cobertura = coberturas_disponibles.get(
        state["tipo_reclamo"],
        {"cubierto": False, "tipos_cubiertos": [], "deducible": 0, "limite_cobertura": 0}
    )
    
    eventos.append({
        "nodo": "validar_cobertura",
        "timestamp": timestamp,
        "detalle": f"API externa respondió OK (intento {intento}). Cobertura: {'SÍ' if cobertura['cubierto'] else 'NO'}"
    })
    
    print(f"   ✅ API respondió exitosamente (intento #{intento})")
    print(f"   Cobertura: {'SÍ' if cobertura['cubierto'] else 'NO'}")
    if cobertura["cubierto"]:
        print(f"   Deducible: ${cobertura['deducible']:,.2f}")
        print(f"   Límite: ${cobertura['limite_cobertura']:,.2f}")
    
    return {
        "cobertura": cobertura,
        "eventos": eventos,
        "errores": errores,
        "intento_api": intento,
        "simular_fallo": False,  # Ya no simular fallo en siguientes intentos
    }


def estimar_monto(state: EstadoReclamo) -> dict:
    """Nodo 4: Estima el monto a pagar por el reclamo.
    
    Responsabilidad: Calcular el monto estimado basándose en el
    tipo de reclamo, la cobertura disponible y el deducible.
    Aplica reglas de negocio para la estimación.
    """
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    
    cobertura = state.get("cobertura", {})
    
    # Simulación de montos base por tipo de reclamo
    montos_base = {
        "vehicular": 8500.0,
        "hogar": 15000.0,
        "salud": 3200.0,
        "vida": 100000.0,
    }
    
    monto_base = montos_base.get(state["tipo_reclamo"], 0.0)
    deducible = cobertura.get("deducible", 0.0)
    limite = cobertura.get("limite_cobertura", 0.0)
    
    # Aplicar deducible
    monto_estimado = max(0, monto_base - deducible)
    
    # Verificar que no exceda el límite
    monto_estimado = min(monto_estimado, limite)
    
    eventos.append({
        "nodo": "estimar_monto",
        "timestamp": timestamp,
        "detalle": f"Monto base: ${monto_base:,.2f} | Deducible: ${deducible:,.2f} | Estimado: ${monto_estimado:,.2f}"
    })
    
    print(f"\n💰 ESTIMACIÓN DE MONTO")
    print(f"   Monto base del reclamo: ${monto_base:,.2f}")
    print(f"   Deducible aplicado:     -${deducible:,.2f}")
    print(f"   Monto estimado:         ${monto_estimado:,.2f}")
    
    return {
        "monto_estimado": monto_estimado,
        "eventos": eventos,
    }


def decidir(state: EstadoReclamo) -> dict:
    """Nodo 5: Toma la decisión final sobre el reclamo.
    
    Responsabilidad: Evaluar toda la información recopilada
    y determinar si el reclamo se aprueba, queda en revisión
    o se rechaza. Aplica reglas de negocio.
    
    Reglas de decisión:
    - RECHAZADO: Póliza inválida o sin cobertura
    - REVISIÓN: Monto > $10,000 (requiere supervisión)
    - APROBADO: Todos los criterios cumplidos y monto <= $10,000
    """
    timestamp = datetime.now().isoformat()
    eventos = list(state.get("eventos", []))
    
    cobertura = state.get("cobertura", {})
    monto = state.get("monto_estimado", 0)
    poliza_valida = state.get("poliza_valida", False)
    
    # Reglas de decisión
    if not poliza_valida:
        decision = "rechazado"
        razon = "Póliza no válida o inactiva"
    elif not cobertura.get("cubierto", False):
        decision = "rechazado"
        razon = "El tipo de siniestro no está cubierto por la póliza"
    elif monto > 10000:
        decision = "revision"
        razon = f"Monto estimado (${monto:,.2f}) excede el umbral de aprobación automática ($10,000)"
    else:
        decision = "aprobado"
        razon = f"Todos los criterios cumplidos. Monto: ${monto:,.2f}"
    
    eventos.append({
        "nodo": "decidir",
        "timestamp": timestamp,
        "detalle": f"Decisión: {decision.upper()} - {razon}"
    })
    
    emoji = {"aprobado": "✅", "revision": "⚠️", "rechazado": "❌"}
    print(f"\n{'='*60}")
    print(f"{emoji.get(decision, '❓')} DECISIÓN FINAL: {decision.upper()}")
    print(f"   Razón: {razon}")
    print(f"{'='*60}")
    
    return {
        "decision": decision,
        "eventos": eventos,
    }


# ============================================================
# 3. ENRUTAMIENTO CONDICIONAL
# ============================================================

def verificar_poliza_valida(state: EstadoReclamo) -> str:
    """Decide si continuar o ir directo a decisión si la póliza es inválida."""
    if state.get("poliza_valida", False):
        return "validar_cobertura"
    else:
        return "decidir"


# ============================================================
# 4. CONSTRUCCIÓN Y COMPILACIÓN DEL GRAFO
# ============================================================

def construir_grafo():
    """Construye y compila el grafo de LangGraph para reclamos de seguro.
    
    Arquitectura del grafo:
    
    recibir_reclamo → validar_poliza → [condicional]
                                          ├── poliza válida → validar_cobertura → estimar_monto → decidir → END
                                          └── poliza inválida → decidir → END
    
    Checkpoint recomendado: Antes de validar_cobertura (API externa)
    
    Returns:
        graph: Grafo compilado con checkpointer InMemorySaver
        checkpointer: Referencia al checkpointer para inspección
    """
    # Crear el grafo con el estado tipado
    builder = StateGraph(EstadoReclamo)
    
    # Agregar nodos
    builder.add_node("recibir_reclamo", recibir_reclamo)
    builder.add_node("validar_poliza", validar_poliza)
    builder.add_node("validar_cobertura", validar_cobertura)
    builder.add_node("estimar_monto", estimar_monto)
    builder.add_node("decidir", decidir)
    
    # Definir flujo (edges)
    builder.set_entry_point("recibir_reclamo")
    builder.add_edge("recibir_reclamo", "validar_poliza")
    
    # Enrutamiento condicional después de validar póliza
    builder.add_conditional_edges(
        "validar_poliza",
        verificar_poliza_valida,
        {
            "validar_cobertura": "validar_cobertura",
            "decidir": "decidir",
        }
    )
    
    builder.add_edge("validar_cobertura", "estimar_monto")
    builder.add_edge("estimar_monto", "decidir")
    builder.add_edge("decidir", END)
    
    # Configurar checkpointer para persistencia
    checkpointer = MemorySaver()
    
    # Compilar el grafo
    graph = builder.compile(checkpointer=checkpointer)
    
    return graph, checkpointer


# ============================================================
# 5. FUNCIONES DE UTILIDAD
# ============================================================

def mostrar_estado_final(state: dict):
    """Muestra un resumen formateado del estado final del reclamo."""
    print(f"\n{'='*60}")
    print(f"📊 ESTADO FINAL DEL RECLAMO")
    print(f"{'='*60}")
    print(f"  Reclamo ID:      {state.get('reclamo_id', 'N/A')}")
    print(f"  Cliente:         {state.get('cliente', 'N/A')}")
    print(f"  Póliza:          {state.get('poliza', 'N/A')}")
    print(f"  Tipo:            {state.get('tipo_reclamo', 'N/A')}")
    print(f"  Póliza válida:   {state.get('poliza_valida', 'N/A')}")
    print(f"  Cobertura:       {state.get('cobertura', {}).get('cubierto', 'N/A')}")
    print(f"  Monto estimado:  ${state.get('monto_estimado', 0):,.2f}")
    print(f"  Decisión:        {state.get('decision', 'N/A').upper()}")
    print(f"  Errores:         {len(state.get('errores', []))}")
    print(f"{'='*60}")
    
    print(f"\n📝 TRAZABILIDAD DE EVENTOS:")
    for i, evento in enumerate(state.get("eventos", []), 1):
        print(f"  {i}. [{evento['nodo']}] {evento['detalle']}")
    
    if state.get("errores"):
        print(f"\n⚠️  ERRORES REGISTRADOS:")
        for i, error in enumerate(state.get("errores", []), 1):
            print(f"  {i}. [{error['nodo']}] Intento {error['intento']}: {error['error']}")


def mostrar_checkpoints(checkpointer, config: dict):
    """Muestra los checkpoints almacenados para un thread dado."""
    print(f"\n{'='*60}")
    print(f"💾 CHECKPOINTS ALMACENADOS")
    print(f"{'='*60}")
    
    checkpoints = list(checkpointer.list(config))
    for i, cp in enumerate(checkpoints):
        metadata = cp.metadata or {}
        print(f"  Checkpoint {i+1}:")
        print(f"    ID:     {cp.config.get('configurable', {}).get('checkpoint_id', 'N/A')}")
        print(f"    Nodo:   {metadata.get('source', 'N/A')}")
        print(f"    Step:   {metadata.get('step', 'N/A')}")
        print(f"    Writes: {metadata.get('writes', {}).keys() if metadata.get('writes') else 'N/A'}")
    
    return checkpoints


# ============================================================
# 6. EJECUCIÓN PRINCIPAL (DEMO)
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  PROYECTO M3 - OPCIÓN B: RECLAMO DE SEGURO")
    print("  LangGraph: Persistencia, Checkpointing y Replay")
    print("=" * 60)
    
    # Construir el grafo
    graph, checkpointer = construir_grafo()
    
    # Datos de ejemplo del reclamo
    datos_reclamo = {
        "reclamo_id": "",
        "cliente": "Juan Pérez",
        "poliza": "POL-001",
        "tipo_reclamo": "vehicular",
        "descripcion": "Colisión en intersección. Daño en panel frontal y faro izquierdo.",
        "poliza_valida": False,
        "cobertura": {},
        "monto_estimado": 0.0,
        "decision": "",
        "errores": [],
        "eventos": [],
        "intento_api": 0,
        "simular_fallo": True,  # Activar simulación de fallo
    }
    
    # Configuración con thread_id para persistencia
    thread_id = f"thread-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"\n🧵 Thread ID: {thread_id}")
    
    # --------------------------------------------------------
    # PARTE 1: EJECUCIÓN CON FALLO (Primera ejecución)
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("  PARTE 1: EJECUCIÓN INICIAL (con fallo de API)")
    print("=" * 60)
    
    try:
        resultado = graph.invoke(datos_reclamo, config)
        mostrar_estado_final(resultado)
    except Exception as e:
        print(f"\n🛑 FLUJO INTERRUMPIDO: {e}")
        print("   El flujo se detuvo debido a un fallo en la API externa.")
        print("   El estado fue guardado en el último checkpoint exitoso.")
    
    # Mostrar checkpoints guardados
    checkpoints = mostrar_checkpoints(checkpointer, config)
    
    # --------------------------------------------------------
    # PARTE 2: REPLAY DESDE EL CHECKPOINT
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("  PARTE 2: REPLAY DESDE CHECKPOINT")
    print("  (La API externa ahora responde correctamente)")
    print("=" * 60)
    
    # Obtener el estado guardado en el checkpoint
    checkpoint_state = graph.get_state(config)
    
    print(f"\n📍 Estado recuperado del checkpoint:")
    print(f"   Último nodo ejecutado con éxito: validar_poliza")
    print(f"   Próximo nodo a ejecutar: {checkpoint_state.next}")
    
    # Actualizar el estado para desactivar la simulación de fallo
    # Esto simula que la API externa ya está disponible
    graph.update_state(
        config,
        {"simular_fallo": False, "intento_api": 1},
    )
    
    print(f"\n🔄 Ejecutando REPLAY...")
    print(f"   Los nodos previos (recibir_reclamo, validar_poliza) NO se repiten.")
    print(f"   El flujo continúa desde: validar_cobertura")
    
    # Continuar la ejecución desde el checkpoint
    # Usar None como input para continuar desde donde se quedó
    resultado_replay = graph.invoke(None, config)
    
    # Mostrar estado final
    mostrar_estado_final(resultado_replay)
    
    # Mostrar checkpoints finales
    print("\n📋 Checkpoints después del replay:")
    mostrar_checkpoints(checkpointer, config)
    
    print("\n" + "=" * 60)
    print("  ✅ DEMO COMPLETADA EXITOSAMENTE")
    print("  Se demostró:")
    print("  1. Ejecución normal con fallo de API externa")
    print("  2. Persistencia del estado mediante checkpoints")
    print("  3. Replay exitoso desde el último checkpoint")
    print("  4. Los nodos previos NO se repitieron")
    print("=" * 60)
