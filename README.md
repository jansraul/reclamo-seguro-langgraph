# 🛡️ Proyecto M3 - Opción B: Reclamo de Seguro

## LangGraph: Persistencia, Checkpointing y Replay

---

## 📋 Descripción del Proyecto

Este proyecto implementa un sistema de gestión de **reclamos de seguros** utilizando **LangGraph**. El flujo modela el proceso empresarial completo desde la recepción de un reclamo hasta la decisión final (aprobado, en revisión o rechazado).

La **capacidad clave** demostrada es el **Replay**: cuando una API externa falla temporalmente durante la validación de cobertura, el sistema guarda un checkpoint y permite reintentar la ejecución desde ese punto sin repetir los nodos anteriores.

---

## 🏗️ Diagrama del Flujo del Grafo

```
                    ┌──────────────────┐
                    │ recibir_reclamo   │
                    │ (Nodo 1)         │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │ validar_poliza    │
                    │ (Nodo 2)         │
                    └────────┬─────────┘
                             │
                     ┌───────┴───────┐
                     │  ¿Póliza      │
                     │  válida?      │
                     └───┬───────┬───┘
                         │       │
                    SÍ   │       │  NO
                         │       │
            ┌────────────▼──┐    │
            │               │    │
     ☑️ CHECKPOINT          │    │
            │               │    │
   ┌────────▼─────────┐    │    │
   │ validar_cobertura │    │    │
   │ (Nodo 3) - API    │    │    │
   │ ⚡ Puede fallar   │    │    │
   └────────┬─────────┘    │    │
            │               │    │
   ┌────────▼─────────┐    │    │
   │ estimar_monto     │    │    │
   │ (Nodo 4)         │    │    │
   └────────┬─────────┘    │    │
            │               │    │
            └───────┬───────┘    │
                    │            │
           ┌────────▼─────────┐  │
           │     decidir       │◄─┘
           │    (Nodo 5)       │
           └────────┬──────────┘
                    │
                  [END]
```

### Flujo de Replay (cuando falla la API):

```
EJECUCIÓN 1 (con fallo):
  recibir_reclamo ✅ → validar_poliza ✅ → [CHECKPOINT] → validar_cobertura ❌ (API falla)
                                                                    │
                                                            🛑 FLUJO DETENIDO
                                                            💾 Estado guardado

REPLAY (desde checkpoint):
  [NO se repiten nodos anteriores] → validar_cobertura ✅ → estimar_monto ✅ → decidir ✅
                                          │
                                   🔄 API responde OK
```

---

## 📦 Estado del Reclamo

El estado se define como un `TypedDict` con los siguientes campos:

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `reclamo_id` | `str` | Identificador único del reclamo |
| `cliente` | `str` | Nombre del cliente |
| `poliza` | `str` | Número de póliza |
| `tipo_reclamo` | `str` | Tipo de siniestro (vehicular, hogar, salud, vida) |
| `descripcion` | `str` | Descripción del incidente |
| `poliza_valida` | `bool` | Resultado de validación de póliza |
| `cobertura` | `dict` | Información de cobertura de la API |
| `monto_estimado` | `float` | Monto calculado para el reclamo |
| `decision` | `str` | Decisión final: aprobado/revision/rechazado |
| `errores` | `list` | Lista de errores ocurridos |
| `eventos` | `list` | Lista de eventos para trazabilidad |
| `intento_api` | `int` | Contador de intentos de llamada a API |
| `simular_fallo` | `bool` | Flag para simular fallo de API externa |

---

## 🔧 Nodos y Responsabilidades

| Nodo | Responsabilidad |
|------|----------------|
| **recibir_reclamo** | Registra el reclamo, asigna ID único y marca el timestamp de recepción |
| **validar_poliza** | Verifica que la póliza exista, esté activa y vigente en la base de datos interna |
| **validar_cobertura** | Consulta API externa para verificar cobertura. **Aquí ocurre el fallo simulado para demostrar Replay** |
| **estimar_monto** | Calcula el monto estimado aplicando deducible y límite de cobertura |
| **decidir** | Evalúa todos los criterios y emite decisión final (aprobado/revisión/rechazado) |

---

## 💾 Checkpoints y Thread ID

- **Checkpointer:** `InMemorySaver` (memoria volátil para demo; se puede reemplazar por SQLite/PostgreSQL)
- **Thread ID:** Cada ejecución usa un `thread_id` único generado con UUID, lo que permite:
  - Identificar la ejecución
  - Recuperar el estado en cualquier punto
  - Realizar replay desde el último checkpoint exitoso
- **Checkpoint clave:** Se guarda automáticamente después de `validar_poliza` y antes de `validar_cobertura`, que es el nodo donde la API externa puede fallar

---

## 🚀 Instrucciones de Instalación

### Prerrequisitos

- Python 3.10 o superior
- pip

### Pasos

```bash
# 1. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd proyecto-reclamo-seguro

# 2. Crear entorno virtual (opcional pero recomendado)
python -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate    # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## ▶️ Instrucciones de Ejecución

### Ejecución directa (script principal)

```bash
python reclamo_seguro.py
```

Esto ejecutará la demo completa que muestra:
1. Primera ejecución con fallo de API (se detiene en `validar_cobertura`)
2. Estado guardado en checkpoint
3. Replay exitoso desde el checkpoint (la API responde correctamente)
4. Verificación de que los nodos previos no se repiten

### Ejecución en Jupyter Notebook

```bash
jupyter notebook demo_reclamo.ipynb
```

Ejecutar las celdas en orden para ver paso a paso:
- Construcción del grafo
- Ejecución con fallo
- Inspección de checkpoints
- Replay exitoso
- Estado final y trazabilidad

---

## 🔄 Cómo Reproducir el Replay

El replay se demuestra automáticamente en la ejecución, pero estos son los pasos conceptuales:

1. **Primera ejecución** con `simular_fallo=True`:
   - Los nodos `recibir_reclamo` y `validar_poliza` ejecutan correctamente
   - El nodo `validar_cobertura` falla (simula API externa caída)
   - El estado se guarda automáticamente en el checkpoint

2. **Replay** desde el checkpoint:
   - Se recupera el estado guardado con `graph.get_state(config)`
   - Se actualiza `simular_fallo=False` con `graph.update_state()`
   - Se invoca `graph.invoke(None, config)` para continuar
   - Los nodos `recibir_reclamo` y `validar_poliza` NO se repiten
   - `validar_cobertura` ejecuta exitosamente
   - El flujo continúa normalmente hasta la decisión final

---

## 📸 Resultado Esperado de la Demo

```
PARTE 1: EJECUCIÓN INICIAL (con fallo de API)
  📋 Reclamo recibido: REC-XXXXXXXX
  🔍 Validación de póliza: ✅ VÁLIDA
  🌐 Consultando API externa... Intento #1
  ❌ FALLO: Error 503 - Servicio no disponible
  🛑 Flujo interrumpido

PARTE 2: REPLAY DESDE CHECKPOINT
  📍 Estado recuperado del checkpoint
  🔄 Ejecutando replay...
  🌐 Consultando API externa... Intento #2
  ✅ API respondió exitosamente
  💰 Monto estimado: $8,000.00
  ✅ DECISIÓN FINAL: APROBADO

  ✅ DEMO COMPLETADA
  - Nodos previos NO se repitieron
  - Estado persistido correctamente
  - Replay exitoso desde checkpoint
```

---

## 📂 Estructura del Proyecto

```
proyecto-reclamo-seguro/
├── README.md                  # Este archivo
├── requirements.txt           # Dependencias del proyecto
├── reclamo_seguro.py          # Código principal del grafo
├── demo_reclamo.ipynb         # Notebook interactivo de demostración
└── docs/
    └── documentacion_caso.md  # Documentación detallada del caso
```

---

## 🎓 Valor de LangGraph en este Proceso

LangGraph aporta al proceso de reclamos de seguros:

1. **Trazabilidad completa**: Cada paso queda registrado con timestamps y detalles, lo que permite auditar el proceso completo.
2. **Resiliencia ante fallos**: Cuando una API externa falla, el sistema no pierde el progreso. Puede reintentar desde el último punto exitoso.
3. **Eficiencia**: El replay evita re-ejecutar nodos costosos que ya completaron exitosamente, ahorrando tiempo y recursos.
4. **Estado persistente**: El estado del reclamo se mantiene intacto a través de los checkpoints, garantizando consistencia.
5. **Modelado claro del proceso**: El grafo hace explícito el flujo de decisiones, facilitando la comprensión y el mantenimiento del sistema.
