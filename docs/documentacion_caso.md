# Documentación del Caso: Reclamo de Seguro

## 1. Descripción del Problema

En la industria de seguros, el proceso de gestión de reclamos involucra múltiples pasos de validación que dependen de sistemas internos y APIs externas. Un problema frecuente es la **indisponibilidad temporal de servicios externos** (por ejemplo, el servicio de verificación de cobertura), lo que puede interrumpir el flujo y generar pérdida de progreso si no se cuenta con un mecanismo de persistencia y recuperación.

### Problema concreto

Un cliente presenta un reclamo de seguro. El sistema debe:
- Validar que la póliza sea válida y esté vigente
- Consultar un servicio externo para verificar la cobertura
- Estimar el monto del reclamo
- Tomar una decisión (aprobar, revisar o rechazar)

Si la API externa de cobertura falla temporalmente, el sistema debe poder **reintentar desde el punto de fallo** sin perder el trabajo ya realizado.

---

## 2. Flujo Elegido

Se eligió la **Opción B: Reclamo de Seguro** porque:
- Representa un proceso empresarial realista con dependencias externas
- El escenario de fallo de API es común en sistemas de producción
- La capacidad de replay es crítica para la continuidad operativa
- Permite demostrar claramente la ventaja de los checkpoints

---

## 3. Decisiones de Diseño

### 3.1 Estado como TypedDict

Se optó por `TypedDict` para definir el estado porque:
- Proporciona tipado estático claro
- Es compatible nativamente con LangGraph
- Permite documentar cada campo con su propósito
- Facilita la validación durante el desarrollo

### 3.2 Simulación de fallo controlada

Se usa un campo `simular_fallo` en el estado para controlar cuándo la API falla:
- En la primera ejecución (`simular_fallo=True`), el nodo `validar_cobertura` lanza una excepción en el primer intento
- Para el replay, se actualiza el estado con `simular_fallo=False` mediante `update_state`
- Esto permite una demostración reproducible y controlada

### 3.3 Trazabilidad con lista de eventos

Cada nodo agrega un registro a la lista `eventos` del estado con:
- Nombre del nodo que generó el evento
- Timestamp exacto
- Descripción del resultado

Esto permite auditar todo el proceso y verificar que durante el replay no se repiten nodos anteriores.

### 3.4 Enrutamiento condicional

Si la póliza es inválida, el flujo salta directamente al nodo `decidir` (con resultado "rechazado"), evitando consultas innecesarias a la API externa y cálculos de monto.

### 3.5 Reglas de decisión

| Condición | Decisión |
|-----------|----------|
| Póliza inválida | Rechazado |
| Sin cobertura | Rechazado |
| Monto > $10,000 | Revisión (requiere supervisión) |
| Todo OK y monto ≤ $10,000 | Aprobado |

---

## 4. Checkpoint y Replay

### ¿Dónde se coloca el checkpoint?

El checkpoint se guarda automáticamente **después de cada nodo exitoso**. El checkpoint más relevante para el replay es el que se crea después de `validar_poliza` y antes de `validar_cobertura`, porque es en este último nodo donde puede fallar la API externa.

### ¿Cómo funciona el replay?

1. La primera ejecución falla en `validar_cobertura` (API externa no disponible)
2. LangGraph guarda automáticamente el estado hasta el último nodo exitoso
3. Se recupera el estado con `graph.get_state(config)`
4. Se actualiza el estado con `graph.update_state()` para indicar que la API ya está disponible
5. Se reanuda la ejecución con `graph.invoke(None, config)`
6. El grafo continúa desde `validar_cobertura` sin repetir los nodos anteriores

### ¿Por qué InMemorySaver?

Se usa `InMemorySaver` por simplicidad en la demo. En un entorno de producción se recomienda `SqliteSaver` o `PostgresSaver` para persistencia durable entre reinicios del sistema.

---

## 5. Datos de Ejemplo

### Reclamo de prueba (caso exitoso con replay)

```python
{
    "cliente": "Juan Pérez",
    "poliza": "POL-001",
    "tipo_reclamo": "vehicular",
    "descripcion": "Colisión en intersección. Daño en panel frontal y faro izquierdo.",
    "simular_fallo": True  # Activar fallo de API en primer intento
}
```

### Pólizas disponibles en el sistema

| Póliza | Cliente | Tipo | Vigencia | Activa |
|--------|---------|------|----------|--------|
| POL-001 | Juan Pérez | vehicular | 2027-12-31 | Sí |
| POL-002 | María García | hogar | 2026-06-30 | Sí |
| POL-003 | Carlos López | salud | 2025-01-01 | No |
| POL-004 | Ana Martínez | vida | 2028-03-15 | Sí |

---

## 6. Conclusiones

El uso de LangGraph para modelar el proceso de reclamos de seguros demuestra:

- **Separación clara de responsabilidades**: Cada nodo tiene una función específica y bien definida
- **Resiliencia ante fallos externos**: Los checkpoints permiten recuperar el estado y continuar sin perder progreso
- **Eficiencia operativa**: El replay evita re-ejecutar nodos costosos (validaciones, consultas a BD)
- **Trazabilidad completa**: La lista de eventos registra cada paso para auditoría
- **Escalabilidad conceptual**: El mismo patrón puede extenderse a flujos más complejos con más nodos, APIs y reglas de negocio
