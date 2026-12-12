# Guía de estudio para la defensa individual · Examen final GE703 · G2 Coca-Cola

**Sábado 19/12/2026.** Después del video, cada integrante tiene **2 minutos**: 15 s de pregunta, **75 s de respuesta** y 30 s de repregunta. Nadie puede completar la respuesta de otro. **16 de los 20 puntos son individuales**:

| Criterio | Pts | Qué tienes que demostrar |
|---|---|---|
| I1 Proceso y caso | 8 | Evento, secuencia, datos, reglas, responsables y resultado; justificar la decisión y conectar consecuencias con otros procesos **sin ayuda** |
| I2 Agentes y coordinación | 5 | Qué información recibe cada agente, qué regla aplica, qué entrega; por qué interviene el orquestador; qué hace el agente y qué hace la persona |
| I3 Resultados, evidencia y decisión humana | 3 | Interpretar el resultado con evidencia concreta, justificar la decisión de la persona, reconocer límites y distinguir real / sintético / simulado |

**Fórmula para responder en 75 segundos:** *dato del caso → regla → resultado → quién decide → consecuencia en otro proceso.* Siempre menciona al menos un ID (OT-2026-0107, PED-002, FAC-002) y una cifra.

---

## 1. El caso en 30 segundos (apréndelo de memoria)

> Una parada planificada de 96 horas en la llenadora de Inca Kola 500 ml (OT-2026-0107) deja de producir **240 paquetes**. La reposición al CD se mueve del 06/10 al **12/10**. El 07/10 Comercial Los Olivos pide **600** paquetes por teléfono, pero el ATP es **380**: el ERP responde ATP-PARCIAL y propone **380 el 09/10 + 220 el 12/10**. El Preventista 2 confirma que el cliente acepta y el ERP crea **PED-002 por S/ 13 287,74**. Logística entrega 380 el 09/10 y 220 el 12/10, ambas con POD. Finanzas emite **FAC-002 (S/ 8 415,57)** y **FAC-002-2 (S/ 4 872,17)** y concilia los dos abonos. El agente CEO mide **380 de 600 a tiempo (63 %)**, **S/ 4 872,17 facturados 3 días tarde**, y recomienda a la Gerencia de Operaciones **pre-producir 240 paquetes antes de cada parada (≈ S/ 16,69)**. La decisión la toma la Gerencia.

## 2. Números clave (tarjeta para memorizar)

| Dato | Valor | De dónde sale |
|---|---|---|
| Parada | OT-2026-0107 · ACT-LLN-01 · 03/10 06:00 → 07/10 06:00 · **96 h** | Plan de mantenimiento (sintético) |
| Capacidad de la línea asignada al CD | **60 paquetes/día** | Maestro de activos (supuesto) |
| Capacidad perdida | 60 × 96 / 24 = **240 paquetes** | Regla M2 |
| Reposición | REP-2026-041 · 240 paq · del **06/10** al **12/10** (fin de OT 07/10 + 5 días) | Regla S1 |
| Alerta de cobertura (03/10) | ATP **462** < (9 + 3) × 45 = **540** → faltan 78 | Regla S2 |
| Pedido del cliente | 07/10 · teléfono · **600** paquetes · COT-002-V02 · S/ 20,40 · **8 %** aprobado | CRM |
| ATP el 07/10 | físico 402 − reservado 22 = **380** (sin la parada sería 620) | ERP, control C5 |
| Promesa alternativa | **380 el 09/10 + 220 el 12/10** | ERP, regla R6 |
| Pedido | **PED-002 · S/ 13 287,74** (base 11 260,80 + IGV 2 026,94) | Solo lo crea el ERP |
| Crédito del cliente | límite **S/ 20 000**, **15 días**; exposición **66 %** (umbral 80 %) | C2 y F5 |
| Entregas | ENT-002 · 09/10 · 380 · POD-002 · ENT-002-2 · 12/10 · 220 · POD-002-2 | Logística |
| Facturas | FAC-002 · **S/ 8 415,57** · vence 24/10 · FAC-002-2 · **S/ 4 872,17** · vence 27/10 | Finanzas F2 y F4 |
| Cálculo FAC-002 | 380 × 20,40 = 7 752 − 8 % (620,16) = 7 131,84 + IGV 18 % (1 283,73) = 8 415,57 | Regla F2 |
| Cobros | 24/10 y 27/10, con referencia, importe exacto → conciliados | Regla F6 |
| Nivel de servicio | 380 de 600 a tiempo = **63 %**; OTIF **no**; saldo **3 días** tarde | CEO K1 |
| Venta diferida | **S/ 4 872,17** · 3 días · costo financiero ≈ **S/ 4,81** (12 % anual) | CEO K2 |
| Opción A | pre-producir 240 paq: 240 × 14,10 × 20 % × 9/365 ≈ **S/ 16,69** por parada | CEO K5 |
| Margen en riesgo | 240 × (18,77 − 14,10) = **S/ 1 120,32**; venta en riesgo **S/ 5 315,10** con IGV | CEO K5 |
| Verificación | **16 de 16** conformes contra el examen parcial y el cálculo a mano | Tabla final |

## 3. Quién hace qué (agente vs. persona)

| Paso | Agente | Regla que decide | Qué hace el agente | Qué decide una persona |
|---|---|---|---|---|
| 1 | Mantenimiento | M1–M4 | Calcula 240 paq perdidos y avisa | Jefe de mantenimiento: la duración de la OT (y si fuera correctiva) |
| 2 | Cadena de suministro | S1–S2 | Reprograma REP al 12/10 y alerta | Planeamiento CD: reasignar stock o pedir transferencias |
| 3–4 | Comercial (+ ERP) | R2, C1–C5, R6 | Envía la solicitud; el ERP valida y propone; el agente escala | **Preventista 2 con el cliente: aceptar 380 + 220** |
| 5, 8 | Logística | L1–L5 | Verifica stock, ventana, camión y POD; registra la entrega | Supervisor de distribución: regularizar una entrega sin POD |
| 6, 9–11 | Finanzas operativas | F1–F7 | Emite facturas y aplica abonos conciliados | Facturación (factura bloqueada) y Tesorería (abono sin referencia) |
| 12 | CEO | K1–K5 | Mide, explica la causa raíz y recomienda | **Gerencia de Operaciones: elegir A, B o C** |
| todos | Orquestador | Rutas y O1–O5 | Enruta por tipo de evento y despacha la continuidad | Ninguna: pausa el caso cuando decide una persona |

**Frase clave:** «Las reglas deciden, la IA solo interpreta y redacta, y las personas aprueban lo que compromete al cliente o a la empresa».

## 4. El orquestador en 5 reglas

- **O1** Mantenimiento → cadena de suministro (la parada quita capacidad).
- **O2** El ERP creó el pedido → logística, **un despacho por tramo** de la promesa.
- **O3** Toda entrega → finanzas, que **vuelve a verificar el POD** (segregación de funciones).
- **O4** Pedido cobrado completo → CEO.
- **O5** Si un agente espera a una persona, el caso **se pausa** hasta la decisión.

Qué **no** hace: no decide montos, fechas ni aprobaciones; no crea documentos; rechaza (y registra) cualquier evento que un agente quiera activar fuera de esa tabla. Decide a quién llamar **solo por el tipo de evento** (`entrega` → logística).

## 5. Real, sintético y simulado (pregunta segura de I3)

- **Real:** la ejecución de las reglas, los cálculos, la base de datos y la bitácora de cada corrida.
- **Sintético:** todos los datos (clientes, precios, la OT, la capacidad, el plan de reposición). Vienen del modelo del examen parcial; no son cifras de ACL.
- **Simulado:** el ERP (SAP ECC) y el CRM sobre SQLite; la llamada del cliente, la firma del POD, la llegada del lote, los abonos del banco y las decisiones de las personas (guion del caso).
- **Límites:** un cliente, un producto con faltante y un CD; supuestos como el lead time de 5 días o el camión de 400 paquetes no se midieron; la opción A supone que la línea tiene holgura antes de la parada.

## 6. Preguntas probables con respuesta modelo (75 s)

### I1 · Proceso y caso

**1. ¿Cuál es el evento que inicia el caso y por qué importa?**
El evento es el inicio de la OT-2026-0107 el 03/10: un preventivo mayor de 96 horas en la llenadora ACT-LLN-01, que es criticidad A y produce Inca Kola 500 ml. Importa porque esa línea aporta 60 paquetes al día al CD Lima Norte: 96 horas son 240 paquetes que no se producen, y por eso la reposición REP-2026-041 se mueve del 06/10 al 12/10. Cuatro días después llega el pedido de Los Olivos y el ATP ya está en 380. Es decir, una decisión de mantenimiento termina afectando la promesa al cliente, la entrega y la facturación.

**2. Explica la secuencia del proceso comercial en el caso.**
El 07/10 el cliente llama y pide 600 paquetes. El agente comercial identifica la cotización aceptada COT-002-V02 y envía la solicitud SOL-002 por el contrato I8. El ERP valida C1 cliente activo, C2 crédito (13 287,74 dentro de 20 000), C3 precio vigente y C4 descuento de 8 % aprobado: todo cumple. Falla C5: el ATP es 380 de 600. El ERP responde ATP-PARCIAL y propone 380 el 09/10 y 220 el 12/10. Eso compromete al cliente, así que el agente escala al Preventista 2, que el 08/10 confirma la aceptación. Con esa evidencia el agente reenvía (EV-05) y el ERP crea PED-002. El agente nunca crea el pedido.

**3. ¿Por qué el ATP es 380?**
El ATP es lo físico menos lo reservado. Al 07/10 el CD tenía 402 paquetes físicos (492 iniciales menos las entregas previas) y 22 reservados por otros pedidos confirmados aún no entregados (10 de PED-001 y 12 de PED-008): 402 − 22 = 380. Si no hubiera parada, los 240 del lote habrían llegado el 06/10 y el ATP sería 620, suficiente para los 600.

**4. ¿Por qué se factura en dos partes?**
Porque la condición de facturación del pedido es «por entrega» y hubo dos entregas: 380 el 09/10 y 220 el 12/10. Finanzas factura solo lo entregado con POD: FAC-002 por S/ 8 415,57 y FAC-002-2 por S/ 4 872,17. La suma es exactamente el pedido, S/ 13 287,74, y la regla F3 impide facturar más que el pedido o duplicar una factura.

**5. ¿Cómo se conecta el caso con logística y con finanzas?**
Logística recibe del orquestador un despacho por tramo. Antes de salir verifica stock (L1: el 09/10 hay 380 para 380; el 12/10 hay 240 para 220 porque llegó el lote), la ventana del cliente (L2: llega 07:20 en una ventana de 07:00 a 12:00), la capacidad del camión (L3: hasta 400) y el POD (L4). Con POD la entrega queda confirmada y pasa a finanzas, que emite la factura con vencimiento a 15 días y luego concilia el abono. Sin la entrega con evidencia no hay cuenta por cobrar, y sin conciliar no hay caja aplicada.

**6. ¿Qué pasa si el cliente rechaza la promesa?**
No se envía la confirmación al ERP y no se crea el pedido: no hay entregas, facturas ni cobros. El caso se cierra sin pedido y queda en la bitácora quién lo decidió. Lo mostramos con la variante «rechaza» (5 de 5 conformes).

**7. ¿Dónde entran producción y abastecimiento?**
Producción entra como la capacidad de la línea de llenado: la parada quita 240 paquetes del plan. El abastecimiento planta → CD es la reposición REP-2026-041, que el agente de cadena reprograma. El abastecimiento de insumos (P2P, por ejemplo preformas) no cambia en este caso, por eso no tiene un agente propio.

### I2 · Agentes y coordinación

**8. ¿Qué hace el orquestador y qué no hace?**
Recibe cada evento y lo envía al agente de su proceso según el tipo: una orden de trabajo va a mantenimiento, una entrega a logística. Luego aplica cinco reglas de continuidad: O1 mantenimiento → cadena, O2 pedido creado → un despacho por tramo, O3 entrega → finanzas, O4 pedido cobrado → CEO y O5 pausa cuando decide una persona. Guarda el identificador del caso y cada paso en la bitácora. No decide montos, fechas ni aprobaciones, y si un agente intenta activar a otro fuera de esa tabla, lo rechaza y lo registra.

**9. ¿Qué recibe y qué entrega el agente de cadena de suministro?**
Recibe de mantenimiento la OT, su fecha de fin y la reposición afectada. Aplica S1: la nueva fecha es el fin de la OT más 5 días de lead time, 07/10 + 5 = 12/10. Aplica S2: con ATP 462 el 03/10 no cubre los 540 paquetes de demanda estimada hasta esa fecha, así que alerta a Planeamiento CD. Entrega la reposición reprogramada y la alerta. El 12/10 registra la llegada de los 240 paquetes (S3) e informa que cubren los 220 pendientes de PED-002 (S4).

**10. ¿Por qué finanzas vuelve a verificar el POD si logística ya lo hizo?**
Por segregación de funciones: quien entrega no decide si se factura. Logística registra la entrega, pero finanzas aplica su propio control F1 antes de emitir. Si la entrega no tiene POD, finanzas bloquea la factura y la escala a Facturación, aunque logística ya la haya escalado al Supervisor de distribución. Así ningún error de un proceso pasa sin control al siguiente.

**11. ¿Dónde está la inteligencia artificial?**
En modo llm, con Gemini o Claude, la IA interpreta el pedido en texto libre usando herramientas de solo lectura (buscar cliente, ver cotizaciones, consultar ATP) y redacta las explicaciones de cada agente. Pero las decisiones las toman reglas con identificador, porque deben ser auditables. Si la IA escribe una cifra que no está en los hechos, la explicación se descarta y queda la plantilla. Si la API falla, el agente sigue en modo reglas. Hoy el resultado es el mismo en ambos modos.

**12. ¿Qué hace el agente CEO y por qué no decide?**
Lee toda la base cuando el pedido queda cobrado y calcula cinco indicadores: nivel de servicio (380 de 600, 63 %, sin OTIF), venta diferida (S/ 4 872,17 por 3 días), cobranza (sin atrasos), la causa raíz (la OT) y el costo de tres alternativas. Recomienda la A, pre-producir 240 paquetes antes de cada parada. No decide porque es una política que compromete producción, inventario y mantenimiento: la decide la Gerencia de Operaciones en el Comité S&OP.

**13. ¿Qué pasa si un agente falla o falta un dato?**
Cada agente escala con causa, opciones, responsable y fecha límite. Por ejemplo, sin stock logística no despacha y escala a Planeamiento CD (L1); un abono sin referencia no se aplica y va a Tesorería con la factura candidata (F6). El orquestador no sigue con ese tramo hasta que una persona decide, y todo queda en la bitácora.

### I3 · Resultados, evidencia y decisión humana

**14. ¿Cómo sabes que el resultado es correcto?**
Porque lo comparamos con dos fuentes independientes. El modelo del examen parcial ya tenía PED-002 por 13 287,74, ENT-002 con 380 y FAC-002 por 8 415,57 con vencimiento 24/10: el sistema los recalcula y coinciden al céntimo. Lo que no estaba en el modelo, como FAC-002-2, se calcula a mano: 13 287,74 − 8 415,57 = 4 872,17. La tabla final da 16 de 16 conformes, y hay 103 pruebas automáticas.

**15. ¿Qué decisión debe tomar una persona y con qué criterio?**
La Gerencia de Operaciones debe decidir la política para la próxima parada de un activo crítico. A: pre-producir 240 paquetes, cuesta ≈ S/ 16,69 por parada en costo de mantener inventario. B: aceptar entregas parciales, con lo que repetimos un OTIF perdido y S/ 4 872,17 de venta diferida. C: mover las paradas, con riesgo técnico. El criterio es comparar el costo de proteger la capacidad con el margen en riesgo (S/ 1 120,32) y la venta en riesgo (S/ 5 315,10). Recomendamos A si la línea tiene holgura antes de la parada.

**16. ¿Qué limitación reconoces?**
Los datos son sintéticos y los sistemas simulados: un cliente, un producto con faltante y un CD. El lead time de 5 días, la demanda de 45 paquetes por día y el camión de 400 son supuestos. El costo de la opción A es un orden de magnitud, no un presupuesto, y supone holgura de la línea. Por eso la presentamos como recomendación y no como decisión.

**17. ¿Qué es real y qué es simulado en el video?**
La ejecución de las reglas, los cálculos y la bitácora son reales: corren en vivo. Los datos son sintéticos. Lo que ocurre fuera del sistema (la llamada, la firma del POD, la llegada del lote, los abonos y las decisiones de las personas) está simulado con un guion. El ERP y el CRM son simulados sobre SQLite: no hay conexión con SAP ni con TUALI.

## 7. Repreguntas difíciles (30 s)

| Repregunta | Respuesta corta |
|---|---|
| ¿Por qué no producir horas extra en vez de pre-producir? | Es otra alternativa válida; no la modelamos porque no tenemos el costo de horas extra. La opción C mueve la parada y la A usa holgura previa. |
| ¿El costo de S/ 16,69 no es demasiado bajo? | Solo es costo de mantener 240 paquetes 9 días (20 % anual); no incluye costo de producirlos antes ni espacio en el CD. Sirve para comparar el orden de magnitud frente a S/ 1 120,32 de margen. |
| ¿Por qué el ERP propone el 12/10 para el saldo? | Porque es la nueva fecha de llegada de la reposición: fin de la OT 07/10 + 5 días. |
| ¿Quién aprobó el 8 % de descuento? | El Supervisor de ventas el 07/10 (control C4); el preventista solo puede dar hasta 5 %. |
| ¿Por qué vence el 24/10? | Emisión 09/10 + 15 días de crédito del cliente. |
| ¿Qué es el POD? | La prueba de entrega: guía firmada por el receptor del cliente. Sin ella no se factura. |
| ¿Qué pasa si llega un abono de otro monto? | F6 no lo aplica: queda como partida no conciliada y Tesorería decide. |
| ¿Qué es OTIF? | On time, in full: el pedido completo a tiempo. Aquí no, porque 220 llegaron 3 días tarde. |
| ¿El orquestador es un agente con IA? | No: es un coordinador determinista. La IA está dentro de los agentes, para interpretar y redactar. |
| ¿Qué cambia si la parada fuera correctiva? | M1 no la acepta como planificada: escala al Jefe de mantenimiento antes de calcular impactos. |

## 8. Reparto sugerido para estudiar (todos deben saber el caso completo)

| Integrante | Profundiza en | Preguntas de práctica |
|---|---|---|
| Salvador | Orquestador, IA y decisión gerencial | 8, 11, 12, 15 |
| José | Mantenimiento, cadena de suministro y producción | 1, 7, 9 |
| Gianmarco | Comercial, ATP y cálculos de factura | 2, 3, 4, 14 |
| David | Logística, finanzas y límites | 5, 10, 13, 16, 17 |

**Práctica:** cronometren 75 segundos por pregunta, de a dos (uno pregunta y repregunta). Usen el informe visual (`caso_PED-002_normal.html`) como apoyo para memorizar el recorrido.
