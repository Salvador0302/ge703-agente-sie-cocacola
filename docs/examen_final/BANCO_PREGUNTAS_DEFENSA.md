# Banco de preguntas para la defensa · Examen final GE703 · G2 Coca-Cola

**Sábado 19/12/2026 · 2 minutos por persona: 15 s de pregunta, 75 s de respuesta, 30 s de repregunta.** Nadie completa la respuesta de otro.

Qué dicen las instrucciones oficiales del examen sobre las preguntas: se preparan «tras revisar los entregables del grupo» y tratan **el caso, las reglas del proceso, cómo actúan los agentes, sus resultados y las decisiones humanas**. No hay defensa de programación. «No se requieren cálculos complejos». El docente observa tres cosas: I1 proceso y caso (8 pts), I2 agentes y coordinación (5) e I3 resultados, evidencia y decisión humana (3).

**Cómo está ordenado.** Por tipo de pregunta, de la más a la menos probable. Dentro de cada tipo, también de más a menos probable (★★★ casi seguro · ★★ probable · ★ posible). Las preguntas están escritas largas y contextualizadas, como las genera una IA a partir de los entregables. Cada una trae una respuesta modelo de unos 75 segundos y, cuando aplica, una repregunta.

**Fórmula para responder:** *dato del caso (con ID y cifra) → regla → resultado → quién decide → consecuencia en otro proceso.* Si no sabes un detalle, di qué regla o qué agente lo decide y qué cifra del caso lo muestra. No inventes.

---

## 0. Tarjeta de cifras (apréndela)

**Caso del examen parcial (teléfono, 07/10/2026) → PED-002**

| Dato | Valor |
|---|---|
| Parada | OT-2026-0107 · llenadora ACT-LLN-01 · criticidad A · 96 h (03/10 06:00 → 07/10 06:00) |
| Capacidad perdida (M2) | 60 paq/día × 96 / 24 = **240 paquetes** |
| Reposición (S1) | REP-2026-041: del 06/10 al **12/10** (fin de OT 07/10 + 5 días) |
| Alerta (S2) | ATP 462 < (9 + 3) × 45 = 540 → faltan 78 |
| Pedido | Los Olivos (CLI-002) pide **600** · COT-002-V02 · S/ 20,40 · descuento 8 % |
| ATP el 07/10 | 402 físico − 22 reservados = **380** (sin la parada: 620) |
| Promesa | **380 el 09/10 + 220 el 12/10** · acepta el Preventista 2 el 08/10 |
| Pedido | **PED-002 · S/ 13 287,74** (11 260,80 + IGV 2 026,94) |
| Entregas | ENT-002 (380, POD-002) · ENT-002-2 (220, POD-002-2) |
| Facturas | FAC-002 **S/ 8 415,57** (vence 24/10) · FAC-002-2 **S/ 4 872,17** (vence 27/10) |
| Crédito | límite S/ 20 000 a 15 días · exposición **66 %** (alerta desde 80 %) |
| CEO | 380 de 600 a tiempo = **63 %** · OTIF no · S/ 4 872,17 diferidos 3 días (≈ S/ 4,81) |
| Decisión | Opción A: pre-producir 240 paq ≈ **S/ 16,69** por parada · margen en riesgo **S/ 1 120,32** · venta en riesgo S/ 5 315,10 |
| Verificación | **16 de 16** conformes · 122 pruebas automáticas (1 omitida) |

**Caso de la tienda (hoy, viernes 18/12/2026) → WEB-0006 → PED-106**

| Dato | Valor |
|---|---|
| Cliente y pedido | Los Olivos (999333444) pide 600 Inca Kola 500 ml en la tienda |
| Respuesta | **PROPUESTA: 380 el lunes 21/12 + 220 el miércoles 23/12** |
| Stock (S6) | 402 − 22 = 380 · saldo de 220 sale de la reposición REP-SIM del 23/12 (cupo libre 240) |
| Mantenimiento (M5) | SIN-PARADAS: hoy ninguna parada afecta al producto (la OT fue en octubre) |
| Crédito (F8) | S/ 13 721,04 = **69 %** de S/ 20 000 |
| Facturas (F9) | S/ 8 689,99 + S/ 5 031,05 = S/ 13 721,04 (descuento 5 % de la tienda) |
| Resultado | El cliente acepta → el ERP crea **PED-106** |

---

## A. Proceso y caso (I1) — el tipo más probable

**A1 ★★★ — El evento y la cadena de consecuencias.**
*«En su video, el caso empieza con la orden de trabajo OT-2026-0107 en la llenadora y termina con una recomendación a la gerencia. Explique cuál es el evento que inicia el caso, por qué un hecho de mantenimiento termina afectando a un cliente y a la facturación, y qué procesos recorre esa consecuencia.»*
**R:** El evento es el inicio de la OT-2026-0107 el 03/10: un preventivo de 96 horas en la llenadora ACT-LLN-01, de criticidad A, que aporta 60 paquetes al día al CD Lima Norte. Esas 96 horas son 240 paquetes que no se producen (M2). La reposición REP-2026-041 se mueve del 06/10 al 12/10 (S1). Cuando el 07/10 llega el pedido de 600 de Los Olivos, el ATP es solo 380. Resultado: promesa en dos tramos, dos entregas, dos facturas y un cobro tardío de S/ 4 872,17. La cadena es mantenimiento → capacidad → inventario → promesa al cliente → entrega → factura → caja.
**Repregunta:** *¿Qué habría pasado sin la parada?* — El lote de 240 llegaba el 06/10, el ATP sería 620 y los 600 se entregaban completos en un solo tramo.

**A2 ★★★ — Secuencia completa en un minuto.**
*«Narre de principio a fin el recorrido integrado del caso, indicando en cada paso qué agente actúa, qué regla aplica y qué dato pasa al siguiente.»*
**R:** (1) Mantenimiento calcula 240 paquetes perdidos (M2) y avisa a cadena (O1). (2) Cadena reprograma la reposición al 12/10 (S1) y alerta que el ATP 462 no cubre 540 (S2). (3) El 07/10 el cliente pide 600; el ERP valida C1–C4 y falla C5: ATP 380, responde ATP-PARCIAL y propone 380 + 220. (4) El Preventista 2 confirma que el cliente acepta y el ERP crea PED-002; el orquestador programa dos despachos (O2). (5) Logística entrega 380 el 09/10 con POD-002 y (8) 220 el 12/10 con POD-002-2. (6, 9) Finanzas emite FAC-002 y FAC-002-2 (O3). (10–11) Dos abonos conciliados (F6). (12) El CEO mide 63 % a tiempo y recomienda la opción A a la Gerencia (O4, O5).

**A3 ★★★ — Por qué el ATP es 380.**
*«El ERP responde ATP-PARCIAL con 380 de 600 paquetes. Explique cómo se calcula el ATP, de dónde salen los números y qué papel juega la parada.»*
**R:** ATP es lo que puedo prometer: stock físico menos lo ya reservado por otros pedidos. El 07/10 el CD tenía 402 físicos y 22 reservados por pedidos confirmados que aún no salieron (10 de PED-001 y 12 de PED-008): 402 − 22 = 380. Sin la parada habrían llegado los 240 del lote y el ATP sería 620. La validación es el control C5 del contrato CRM–ERP.

**A4 ★★★ — Por qué dos tramos y por qué esas fechas.**
*«La promesa alternativa es 380 el 09/10 y 220 el 12/10. ¿Por qué el saldo se promete para el 12/10 y no antes o después? ¿Qué regla lo respalda y quién decide aceptarla?»*
**R:** El 12/10 es la fecha de llegada de la reposición reprogramada: fin de la OT (07/10) + 5 días de lead time (S1). Solo se promete el saldo cuando hay una reposición que lo respalde. Como una entrega parcial compromete al cliente, la regla R6 exige su aceptación: el agente escala y el Preventista 2 la confirma el 08/10. Sin esa aceptación el ERP no crea el pedido.

**A5 ★★★ — Quién crea el pedido.**
*«Su informe afirma que el agente comercial nunca crea el pedido. ¿Quién lo crea, bajo qué condiciones y por qué se diseñó así?»*
**R:** Solo el ERP crea pedidos (decisión de arquitectura ADR-003 y regla K6). El agente comercial interpreta la solicitud y envía la solicitud por el contrato CRM–ERP (I8). El ERP valida C1 cliente activo, C2 crédito, C3 precio vigente, C4 descuento aprobado y C5 disponibilidad. Con ATP parcial, exige la aceptación del cliente. Se diseñó así para que la fuente de verdad del compromiso sea el ERP y quede auditable.

**A6 ★★★ — Facturación en dos partes.**
*«¿Por qué el pedido PED-002 se factura con dos facturas distintas y cómo se calcula el importe de cada una?»*
**R:** La condición es facturar por entrega, y hubo dos entregas con POD. F2: cantidad × S/ 20,40 × 0,92 + IGV 18 %. FAC-002: 380 × 20,40 = 7 752; menos 8 % (620,16) = 7 131,84; más IGV 1 283,73 = **S/ 8 415,57**, vence 24/10 (entrega 09/10 + 15 días). FAC-002-2 = 13 287,74 − 8 415,57 = **S/ 4 872,17**. F3 asegura que lo facturado nunca supere el pedido ni se duplique.

**A7 ★★★ — Conexión con logística y finanzas.**
*«Describa cómo la entrega del 09/10 desencadena la factura. ¿Qué evidencia debe existir y qué ocurre si falta?»*
**R:** Logística verifica stock (L1: 380 ≥ 380), ventana de la dirección (L2: llega 07:20 en 07:00–12:00) y camión (L3: ≤ 400), y confirma la entrega solo con POD y receptor (L4). El orquestador pasa la entrega a finanzas (O3), que vuelve a verificar el POD (F1) antes de emitir. Sin POD no hay factura: se bloquea y se escala. Sin entrega con evidencia no existe cuenta por cobrar.

**A8 ★★ — Nivel de servicio y OTIF.**
*«El CEO reporta 63 % a tiempo y OTIF no cumplido. Explique cómo se obtienen esos indicadores y qué significan para el cliente y para la empresa.»*
**R:** K1: de 600 paquetes pedidos, 380 llegaron en la fecha comprometida original: 380/600 = 63 %. OTIF es «a tiempo y completo»: no se cumplió porque 220 llegaron el 12/10, tres días después. Para el cliente es un pedido incompleto el primer día; para la empresa es venta diferida (S/ 4 872,17 facturados y cobrados 3 días más tarde, costo financiero ≈ S/ 4,81 al 12 % anual).

**A9 ★★ — Responsables humanos.**
*«Identifique, proceso por proceso, qué decisiones quedan en manos de una persona y cuáles puede tomar el agente.»*
**R:** Mantenimiento: el Jefe de mantenimiento decide la duración y una parada correctiva. Cadena: Planeamiento CD decide reasignar stock. Comercial: el Preventista 2 confirma con el cliente la promesa parcial. Logística: el Supervisor de distribución regulariza una entrega sin POD. Finanzas: Facturación resuelve una factura bloqueada y Tesorería un abono sin referencia. CEO: la Gerencia de Operaciones elige la política A, B o C. Los agentes calculan, validan, registran y recomiendan.

**A10 ★★ — Qué pasa si el cliente rechaza.**
*«Si el cliente rechaza la promesa de 380 más 220, ¿qué hace el sistema y qué queda registrado?»*
**R:** No se envía la confirmación al ERP, por lo que no se crea pedido: no hay entregas, facturas ni cobros. El caso se cierra sin pedido y la bitácora guarda quién decidió y cuándo. Es una de las variantes que ejecutamos. En la tienda aparece como «rechazado por el cliente» (K9).

**A11 ★★ — Dónde entran producción y abastecimiento.**
*«Las instrucciones piden explicar producción y abastecimiento según su pertinencia. ¿Cómo aparecen en su caso?»*
**R:** Producción entra como capacidad de la línea de llenado: la parada quita 240 paquetes al plan. El abastecimiento planta → CD es la reposición REP-2026-041, que el agente de cadena reprograma. El abastecimiento de insumos (preformas, concentrado) no cambia en este caso, por eso no tiene agente propio y lo declaramos como fuera de alcance.

**A12 ★★ — El problema de negocio de origen.**
*«¿Cuál es el problema de negocio que el grupo arrastra desde las prácticas anteriores y cómo lo resuelve el caso?»*
**R:** Los pedidos del canal tradicional que no entran por TUALI (teléfono y preventa) se confirman a mano, sin mirar la disponibilidad real. En el examen parcial el comité aprobó «un pedido, un contrato, tres canales»: todos entran al ERP por el mismo contrato I8 con las validaciones C1–C5. El caso muestra lo que pasa después: cómo una parada llega hasta la promesa, la entrega, la factura y la caja.

**A13 ★ — Qué es la OT y qué pasa si fuera correctiva.**
*«La OT-2026-0107 es preventiva y planificada. ¿Qué cambiaría si fuera una parada correctiva en un activo crítico?»*
**R:** M1 exige que la OT esté planificada. Una correctiva en un activo crítico no se procesa sola: se escala al Jefe de mantenimiento antes de calcular el impacto, porque la duración es incierta y el cálculo de capacidad perdida no sería confiable.

---

## B. Agentes y orquestador (I2)

**B1 ★★★ — Qué hace y qué no hace el orquestador.**
*«Explique el rol del orquestador en su sistema: qué recibe, cómo decide a quién llamar, qué reglas aplica entre agentes y qué decisiones no puede tomar.»*
**R:** Recibe eventos y decide a qué agente llamar solo por el tipo de evento (una orden de trabajo va a mantenimiento, una entrega a logística). Luego enlaza los resultados con reglas de continuidad: O1 mantenimiento → cadena, O2 pedido creado → un despacho por tramo, O3 entrega → finanzas, O4 pedido cobrado → CEO, O5 pausa mientras decide una persona. Guarda el identificador del caso y cada paso en la bitácora. No interpreta el negocio ni decide montos, fechas o aprobaciones; y si un agente propone un evento fuera de la tabla, lo rechaza y lo registra.
**Repregunta:** *¿El orquestador usa IA?* — No: es un coordinador determinista. La IA está dentro de algunos agentes para interpretar y redactar.

**B2 ★★★ — Por qué un orquestador y no agentes que se hablan libremente.**
*«¿Por qué el sistema necesita un orquestador en lugar de que cada agente llame directamente al siguiente?»*
**R:** Para que la continuidad sea controlada y auditable. Con una tabla única de reglas (O1–O11), ningún agente puede activar a otro fuera del flujo aprobado. El orquestador mantiene el mismo run, ordena los eventos por fecha de negocio y deja una bitácora completa: se puede reconstruir por qué se llamó a cada agente. Además es el punto donde se pausa el caso cuando decide una persona (O5).

**B3 ★★★ — Qué recibe, qué regla aplica y qué entrega un agente (modelo para cualquiera).**
*«Elija el agente de [mantenimiento / cadena de suministro / logística / finanzas] y explique qué información recibe, qué regla del negocio aplica y qué resultado entrega al siguiente.»*
**R (mantenimiento):** recibe la OT (activo, horas, criticidad, capacidad de la línea). Aplica M2: 60 × 96 / 24 = 240 y M3: afecta toda reposición del producto entre el inicio y el fin + 5 días. Entrega IMPACTO-CAPACIDAD con 240 paquetes y REP-2026-041 afectada, que por O1 usa cadena de suministro.
**R (cadena):** recibe el aviso y el plan de reposición. Aplica S1 (07/10 + 5 = 12/10) y S2 (462 < 540). Entrega la reposición al 12/10 y una alerta de cobertura; el 12/10 registra la recepción (S3) y libera stock para los 220 (S4).
**R (logística):** recibe cada tramo con su cantidad y fecha. Aplica L1 stock, L2 ventana, L3 camión, L4 POD. Entrega ENT-002 y ENT-002-2, que van a finanzas.
**R (finanzas):** recibe entrega con POD, precio y días de crédito. Aplica F1–F7. Entrega FAC-002, FAC-002-2 y los pagos aplicados; al cobrar completo pasa al CEO.

**B4 ★★★ — El agente comercial y el ERP.**
*«Aclare la división de trabajo entre el agente comercial y el ERP simulado en el pedido de Los Olivos. ¿Quién valida, quién propone y quién crea?»*
**R:** El agente identifica la cotización aceptada (R2) y envía la solicitud. El ERP valida C1–C5 y propone la promesa alternativa cuando C5 falla. El agente escala la decisión al Preventista 2 porque compromete al cliente. Con la aceptación, el agente reenvía y el ERP crea PED-002. El agente interpreta y escala; el ERP valida y crea; la persona acepta.

**B5 ★★★ — Segregación de funciones: por qué finanzas verifica otra vez el POD.**
*«Logística ya confirmó la entrega con POD. ¿Por qué el agente de finanzas vuelve a verificarlo antes de facturar?»*
**R:** Por segregación de funciones: quien entrega no decide si se factura. Finanzas aplica su propio control F1 y, si falta el POD, bloquea la factura y la escala a Facturación aunque logística ya haya escalado. Así un error de un proceso no pasa sin control al siguiente.

**B6 ★★★ — El agente CEO.**
*«Explique qué calcula el agente CEO, por qué solo recomienda y quién decide.»*
**R:** Se activa cuando el pedido queda cobrado completo (O4). Calcula K1 nivel de servicio 63 %, K2 venta diferida S/ 4 872,17 por 3 días, cobranza sin atrasos, causa raíz (la OT) y el costo de tres alternativas. Recomienda la A. No decide porque es una política que compromete producción, inventario y mantenimiento: la decide la Gerencia de Operaciones en el Comité S&OP. En el código figura como «recomienda, no decide».

**B7 ★★ — Cómo se garantiza que cada paso usa el dato del anterior.**
*«¿Cómo asegura el sistema que la información fluya con coherencia entre seis agentes?»*
**R:** Todos trabajan sobre la misma base (ERP y CRM simulados) y el mismo identificador de caso. Cada documento referencia al anterior: PED-002 → ENT-002 → FAC-002 → PAG-002-1. La bitácora guarda por paso la regla evaluada, los IDs, las cifras, a quién se escaló y la fecha de negocio, y se consulta por run.

**B8 ★★ — La pausa por decisión humana (O5).**
*«¿Qué ocurre en el sistema cuando un agente necesita que una persona decida?»*
**R:** El agente deja el resultado en estado de espera con la causa, las opciones, el responsable y la fecha límite. La regla O5 pausa el caso: el orquestador no avanza ese tramo hasta recibir la decisión humana. En el caso hay dos pausas: la aceptación del cliente (Preventista 2) y la política de paradas (Gerencia).

**B9 ★★ — Acción del agente frente a acción de la persona.**
*«Distinga con ejemplos del caso qué hace el agente y qué hace una persona. ¿Por qué esa frontera?»*
**R:** Agente: calcula (240 paquetes), valida (C1–C5), despacha, factura, concilia y recomienda. Persona: confirma con el cliente, regulariza una entrega sin POD, resuelve un abono sin referencia, decide la política. La frontera es el compromiso: lo que obliga al cliente o compromete recursos de la empresa lo aprueba una persona; lo que es cálculo con regla fija lo hace el agente.

**B10 ★★ — Las reglas O6 a O11 de la tienda.**
*«La tienda agrega reglas de continuidad O6 a O11. ¿En qué se diferencia ese recorrido del caso O1–O5?»*
**R:** En O1–O5 el caso parte de un evento de mantenimiento y avanza hacia el cobro. En O6–O11 parte del pedido del cliente y los seis agentes lo revisan antes de responder: comercial → mantenimiento (M5) → cadena (S6, S7) → logística (L1–L3) → finanzas (F8, F9) → CEO, que consolida y responde al cliente en lenguaje simple (K6–K9). O11 devuelve al CEO la decisión del cliente. Lo que cambia es el disparador y el orden; las reglas siguen siendo fijas.

**B11 ★★ — Qué pasa si un agente propone algo fuera de lo permitido.**
*«¿Qué impide que un agente active a otro por su cuenta?»*
**R:** La tabla CONTINUIDAD del orquestador es la única fuente de rutas permitidas. Si un agente propone un evento sin regla, el orquestador lo rechaza y lo registra. Por eso el flujo aprobado no se puede saltar.

**B12 ★ — Dónde está la IA en los agentes.**
*«¿Qué parte del trabajo de los agentes hace la IA generativa y qué parte las reglas?»*
**R:** La IA (Gemini o Claude, opcional) interpreta el pedido en texto libre y redacta las explicaciones. Las decisiones las toman reglas con identificador. Si la IA escribe una cifra que no está en los hechos, la explicación se descarta y queda la plantilla; si la API falla, el agente sigue en modo reglas. El resultado es el mismo en ambos modos.

---

## C. Resultados, evidencia y decisión humana (I3)

**C1 ★★★ — Cómo sabes que el resultado es correcto.**
*«Su informe dice 16 de 16 verificaciones conformes. ¿Contra qué se compara y por qué eso valida el resultado?»*
**R:** Se compara contra dos fuentes independientes. El modelo del examen parcial ya tenía PED-002 por S/ 13 287,74, ENT-002 con 380 y FAC-002 por S/ 8 415,57 con vencimiento 24/10: el sistema los recalcula y coinciden al céntimo. Lo que no estaba en el modelo, como FAC-002-2, se calcula a mano: 13 287,74 − 8 415,57 = 4 872,17. Además hay 122 pruebas automáticas y la bitácora de cada corrida.

**C2 ★★★ — La decisión humana y su criterio.**
*«Describa la decisión que debe tomar la Gerencia de Operaciones, las alternativas y con qué evidencia del caso la sustentaría.»*
**R:** Decidir la política para la próxima parada de un activo crítico. A: producir antes 240 paquetes de stock de seguridad (≈ S/ 16,69 por parada). B: mantener la política y aceptar entregas parciales (repite 63 % y S/ 4 872,17 diferidos). C: mover las paradas a semanas de menor demanda (riesgo técnico). El criterio es el costo de proteger la capacidad frente al margen en riesgo (240 × (18,77 − 14,10) = S/ 1 120,32) y la venta en riesgo (S/ 5 315,10), siempre que la línea tenga holgura antes de la parada.

**C3 ★★★ — Real, sintético y simulado.**
*«Distinga qué parte de lo que muestran el video y el informe es ejecución real, qué son datos sintéticos y qué está simulado.»*
**R:** Real: la ejecución de las reglas, los cálculos, la base SQLite, la tienda con inicio de sesión y la bitácora. Sintético: clientes, precios, la OT, la capacidad y el plan de reposición; vienen del modelo del examen parcial y no son cifras de ACL. Simulado: el ERP (SAP ECC) y el CRM sobre SQLite, el banco, el transportista, la firma del POD, la llegada del lote y las decisiones de las personas. Nunca presentamos la simulación como ejecución real.

**C4 ★★★ — Limitaciones.**
*«¿Qué limitaciones reconocen en su solución y cómo afectan la decisión?»*
**R:** Un cliente, un producto con faltante y un CD. Supuestos no medidos: lead time de 5 días, demanda de 45 paquetes por día, camión de 400, costo de capital 12 %, costo de inventario 20 %. El costo de la opción A es un orden de magnitud, no un presupuesto, y supone holgura de la línea. En la tienda, el stock viene de un seed cortado al 07/10/2026. Por eso presentamos la opción A como recomendación y no como decisión.

**C5 ★★ — Interpretar un resultado concreto.**
*«El video muestra 380 de 600 a tiempo y S/ 4 872,17 diferidos. ¿Qué significan esas cifras y qué decisión sugieren?»*
**R:** 380/600 = 63 % de nivel de servicio: más de un tercio del pedido llegó tarde. El saldo se facturó y cobró 3 días después. Eso sugiere que el problema no es el pedido sino la política de paradas: la causa raíz es la OT sin stock de seguridad. Por eso la decisión es de política, no del pedido.

**C6 ★★ — Por qué la opción A y qué la haría fallar.**
*«El costo de la opción A es ≈ S/ 16,69, muy inferior al margen en riesgo. ¿Es suficiente para recomendarla? ¿Qué falta?»*
**R:** Compara el orden de magnitud: mantener 240 paquetes 9 días al 20 % anual cuesta ≈ S/ 16,69 frente a S/ 1 120,32 de margen en riesgo. No incluye el costo de producirlos antes ni el espacio en el CD, y supone que la línea tiene holgura antes de la parada. Por eso es una recomendación sujeta a esa condición y la Gerencia debe validarla.
**Repregunta:** *¿Por qué no horas extra?* — Es una alternativa válida que no modelamos por falta del costo de horas extra.

**C7 ★★ — Cómo repetir la prueba.**
*«Si el docente quisiera reproducir su resultado, ¿qué pasos seguiría y qué versión usaría?»*
**R:** Agente SIE 5.2.0. Desde la carpeta de agentes: `python -m sie caso` ejecuta el caso y termina en 16 de 16 conformes. Para la tienda, abrir la app (`abrir_app.bat`), entrar como Los Olivos (999333444), pedir 600 Inca Kola 500 ml y aceptar; con `SIE_FECHA_PORTAL=examen` se reproduce el 07/10. `reiniciar_portal.bat` devuelve el estado inicial. La evidencia está en `pruebas/evidencia_final/` y en la bitácora.

**C8 ★ — Qué indicador alertaría a la gerencia.**
*«Si el canal comercial confirma un pedido que el almacén no puede atender, ¿qué dato verificarían primero y qué indicador alertaría?»*
**R:** Primero la disponibilidad prometible (ATP: físico menos reservado), antes de confirmar. El indicador que alerta es el nivel de servicio / OTIF y la alerta de cobertura (S2: ATP frente a la demanda hasta la reposición + 3 días). En el caso, S2 alertó el 03/10 con 462 < 540.

**C9 ★ — Una persona que no sigue la recomendación.**
*«¿Qué pasa si la Gerencia elige B o C en lugar de A?»*
**R:** El agente no impone: recomienda. Con B se repiten las entregas parciales; con C mantenimiento asume el riesgo técnico de postergar. La decisión humana queda registrada y el sistema seguiría calculando los mismos indicadores en la próxima parada.

---

## D. La tienda web y la consulta (lo que más se ve en el video)

**D1 ★★★ — El pedido de hoy en la tienda.**
*«En el video, Comercial Los Olivos pide 600 paquetes en la tienda y recibe 380 el lunes 21/12 y 220 el miércoles 23/12. Explique cómo llegaron los agentes a esa propuesta.»*
**R:** El orquestador lleva el pedido por los seis agentes. Comercial: el ERP responde ATP-PARCIAL. Mantenimiento (M5): SIN-PARADAS, la OT fue en octubre. Cadena (S6, S7): 402 − 22 = 380 en el CD y los 220 restantes de la reposición del 23/12, que tiene cupo libre de 240. Logística (L1–L3): un camión por día, llegada 07:20. Finanzas (F8): S/ 13 721,04 llevan la exposición al 69 %. El CEO consolida y responde PROPUESTA. El cliente acepta y el ERP crea PED-106.

**D2 ★★★ — Qué muestra la consulta de pedidos.**
*«En la consulta, el equipo interno ve una tabla de trazabilidad. ¿Qué información da y para qué sirve?»*
**R:** Para cada pedido muestra qué se le consultó a cada agente, quién preguntó y qué respondió; al abrir una fila se ven las reglas evaluadas. Sirve para auditar: se puede reconstruir por qué se prometió 380 + 220. Es la evidencia de la coordinación del orquestador (O6–O11) y viene de la bitácora, no de una presentación.

**D3 ★★ — Cómo se decide que el saldo se promete (S7).**
*«¿En qué condiciones el sistema ofrece una entrega en tramos y cuándo no la ofrece?»*
**R:** Según K7, solo si hay saldo respaldado (S7: la próxima reposición debe tener cupo libre = cantidad − lo que otros pedidos ya esperan), despacho cumplible (L2/L3) y crédito conforme (F8). K8 exige que los tramos sumen lo pedido. Si algo falla, no se ofrece y se responde NO ACEPTADO con el motivo en lenguaje simple y el contacto de su asesor.

**D4 ★★ — Crédito en la tienda.**
*«¿Qué hace el sistema cuando la exposición de crédito del cliente supera el 80 % o el cliente está bloqueado?»*
**R:** F8: la exposición es por cobrar + pedidos abiertos + este pedido, sobre el límite. Desde el 80 % se avisa a Créditos; si supera el límite, o el cliente está bloqueado o con alta pendiente, no se vende y la respuesta es NO ACEPTADO. Los Olivos queda en 69 %, por eso pasa.

**D5 ★★ — Por qué mantenimiento dice «SIN-PARADAS» hoy.**
*«Si el caso gira alrededor de una parada de mantenimiento, ¿por qué en la tienda el agente de mantenimiento informa que no hay paradas?»*
**R:** M5 solo marca una OT como relevante si afecta al producto en la fecha del pedido o antes de su última entrega. La OT-2026-0107 terminó el 07/10 y su efecto llegó hasta el 12/10. Hoy, 18/12, no afecta. En la tienda la causa del faltante es el stock del CD, no una parada. Ese contraste es intencional: el mismo ERP resuelve ambas causas.

**D6 ★★ — Fecha de la tienda.**
*«¿Por qué la tienda usa la fecha de hoy si los datos del caso son de octubre?»*
**R:** Para que ninguna promesa caiga en el pasado: `fecha_negocio()` devuelve la fecha actual. Con `SIE_FECHA_PORTAL=examen` se reproduce el 07/10/2026 del examen parcial. El límite es que el seed está cortado al 07/10, por eso el stock físico es el de esa fecha y la tienda no simula los días intermedios.

**D7 ★★ — Quién crea PED-106 y cuándo.**
*«¿En qué momento exacto se crea el pedido en la tienda?»*
**R:** Cuando el cliente acepta la propuesta. Hasta entonces existe un registro (WEB-0006) en estado PROPUESTA. Con la aceptación, el ERP crea PED-106 (OK-PROMESA-ALT) y el CEO confirma (O11). Es la misma regla K6: solo el ERP crea pedidos y solo con una promesa aceptada.

**D8 ★ — El asistente de compras con IA.**
*«El chat de la tienda usa Gemini. ¿Qué puede y qué no puede hacer?»*
**R:** Atiende al cliente solo con sus propios datos: pedidos, ranking, estado. Cada cifra que escribe se verifica contra los hechos. No confirma pedidos, fechas ni descuentos: eso lo deciden las reglas y el ERP. Si no hay clave o falla la API, responde por reglas.

**D9 ★ — El ranking de ventas.**
*«¿Qué es el ranking de la tienda y de dónde sale?»*
**R:** Es el acumulado del mes en curso de pedidos, con estados como MÁS VENDIDO, TOP, REGULAR o MENOS VENDIDO. Se calcula de los pedidos del portal y se actualiza cada 15 segundos. Es un dato sintético que cambia con los pedidos de la demo.

---

## E. Excepciones y controles

**E1 ★★★ — Entrega sin POD.**
*«¿Qué ocurre si la entrega del 09/10 no tiene prueba de entrega firmada?»*
**R:** L4 no confirma la entrega y la escala al Supervisor de distribución. Aunque lo hiciera, F1 bloquea la factura y la escala a Facturación. No nace cuenta por cobrar hasta regularizar. Es una variante que ejecutamos.

**E2 ★★★ — Abono sin referencia.**
*«¿Qué hace el agente de finanzas con un abono bancario sin referencia o de monto distinto?»*
**R:** F6 aplica un abono solo si su referencia y su importe coinciden con la factura. Si no, no lo aplica: queda como partida no conciliada y se escala a Tesorería con la factura candidata. La persona decide. Así no se aplica caja a la factura equivocada.

**E3 ★★ — Crédito en el caso telefónico.**
*«¿Qué controla el crédito en el pedido PED-002?»*
**R:** C2 en el ERP verifica que 13 287,74 esté dentro del límite de S/ 20 000. F5 mide la exposición: 66 %, bajo el umbral de alerta de 80 %. Si la superara, se avisa a Créditos y no se sigue sin su revisión.

**E4 ★★ — Factura mayor al pedido o duplicada.**
*«¿Qué impide facturar de más o dos veces?»*
**R:** F3: lo facturado no puede superar el pedido ni repetirse; F9 factura una por entrega con importe proporcional. Por eso las dos facturas suman exactamente S/ 13 287,74.

**E5 ★★ — Stock insuficiente en logística.**
*«Si al despachar no hay stock físico para el tramo, ¿qué hace el agente de logística?»*
**R:** L1 no despacha y escala a Planeamiento CD. En el caso, el 12/10 hay 240 y el tramo es de 220, así que pasa; el 09/10 hay 380 para 380.

**E6 ★ — Descuento mayor al aprobado.**
*«¿Qué pasa si el pedido trae un descuento no aprobado?»*
**R:** C4 lo rechaza. El 8 % de PED-002 lo aprobó el Supervisor de ventas el 07/10; el preventista solo puede dar hasta 5 %. El descuento de 5 % de la tienda está dentro de esa política.

---

## F. Teoría del curso aplicada al caso (semanas 9 a 14)

**F1 ★★★ — ATP, disponibilidad y promesa.**
*«Relacione el concepto de disponible para prometer con el caso y explique por qué prometer sin mirarlo es un riesgo.»*
**R:** ATP es lo que puedo comprometer: físico menos reservado más reposiciones confirmadas. Prometer sin mirarlo es lo que hacía el canal telefónico: 600 prometidos con 380 disponibles. Con el contrato I8 y C5, la promesa se calcula antes de comprometer al cliente.

**F2 ★★★ — Order-to-cash.**
*«Ubique en el caso las etapas de pedido a caja y la evidencia que las conecta.»*
**R:** Pedido y crédito (PED-002, C2) → entrega aceptada (ENT-002 con POD) → factura y cartera (FAC-002, vence 24/10) → cobro y aplicación (abono con referencia, F6). Cada etapa tiene su evidencia distinta: factura, cobro y conciliación son eventos diferentes.

**F3 ★★ — Vender no es cobrar.**
*«En clase se discutió que una empresa puede vender más y generar menos caja. ¿Cómo aparece esa idea en su caso?»*
**R:** En Alicorp, las ventas pasaron de 10 598 a 11 764 millones y el flujo operativo bajó de 2 270 a 1 644, porque los pagos adicionales a proveedores superaron los cobros extra. En el caso: PED-002 vale S/ 13 287,74, pero S/ 4 872,17 se entregan, facturan y cobran 3 días tarde. La caja depende de entregar con evidencia, no solo de vender.

**F4 ★★ — Cotejo de tres vías.**
*«En la semana 13 se vio el cotejo de factura de proveedor. ¿Qué compara y cómo se parece al control de finanzas de su caso?»*
**R:** Tres vías compara precio de factura con orden, y cantidad facturada con cantidad recibida. Si compro 100 cajas, recibo 90 y me facturan 100, la diferencia detiene el pago hasta resolver con compras o almacén. En nuestro lado de ventas el control análogo es F1/F3: no facturo más de lo entregado con POD.

**F5 ★★ — Planificación frente a ejecución logística.**
*«Según la semana 12, una carga que cabe puede igual fallar. ¿Qué verifica su agente de logística además de la capacidad?»*
**R:** Caber en peso y volumen no basta: hay que verificar disponibilidad del producto (L1), ventana de recepción del cliente (L2), capacidad del camión (L3) y evidencia de entrega (L4). En el ejemplo de clase, 90 cajas ocupan 900 kg y 3,6 m³ de 1 000 kg y 4 m³, pero cada tienda tiene su ventana y un tiempo de servicio.

**F6 ★★ — Segregación de funciones y control interno.**
*«¿Qué controles internos muestra su caso?»*
**R:** Segregación (logística entrega, finanzas verifica el POD y factura, tesorería concilia), aprobaciones humanas (descuento, aceptación del cliente, política), límites automáticos (crédito 80 %, F3), y bitácora de cada paso.

**F7 ★ — S&OP.**
*«¿Dónde aparece S&OP en su caso?»*
**R:** La decisión sobre paradas la toma la Gerencia de Operaciones en el Comité S&OP: alinea mantenimiento, producción, inventario y ventas. El agente CEO le entrega K1–K5 y las alternativas A, B y C.

**F8 ★ — Lead time y reposición.**
*«¿Qué es el lead time en su caso y qué efecto tiene?»*
**R:** Es el tiempo desde que termina la parada hasta que el lote llega al CD: 5 días (supuesto declarado). Por eso la reposición pasa de 06/10 a 12/10 (07/10 + 5).

**F9 ★ — Asda y el pedido que no se puede atender.**
*«El caso Asda mostró que confirmar un pedido no garantiza atenderlo. ¿Qué evita eso en su sistema?»*
**R:** El pedido no se promete sin ATP, ventana y crédito verificados, y la confirmación de la entrega retorna al ERP con evidencia. Si el almacén no puede atender, el ERP propone un parcial y lo confirma el cliente, en vez de comprometer 600 sin respaldo.

---

## G. Consistencia entre entregables (lo que una IA detecta al contrastar video, informe y ZIP)

**G1 ★★★ — Dos pedidos en un mismo informe.**
*«El informe habla de PED-002 del 07/10 y de PED-106 del 18/12. ¿Son el mismo caso? ¿Por qué mostrar dos?»*
**R:** Es el mismo cliente y el mismo pedido de 600 por dos canales del mismo contrato I8 («un pedido, un contrato, tres canales»). PED-002 es el caso del examen parcial, con la parada como causa, y se lleva hasta el cobro y el CEO. PED-106 es la demostración de hoy en la tienda. Cambian la causa (parada frente a stock del CD), el canal y el descuento (8 % aprobado por el supervisor frente a 5 % de la tienda).

**G2 ★★★ — Stock de octubre en diciembre.**
*«Si estamos en diciembre, ¿por qué el CD tiene 402 paquetes físicos, igual que en octubre?»*
**R:** Es una limitación declarada: el seed de datos está cortado al 07/10/2026 y la tienda no simula los días intermedios; solo la fecha de negocio es la actual. Lo importante es que las reglas se ejecutan de verdad sobre esos datos. Con datos reales de ACL, el stock vendría del ERP.

**G3 ★★ — Por qué las facturas de la tienda no son 380 × precio.**
*«FAC de 8 689,99 y 5 031,05: ¿por qué esos importes?»*
**R:** F9 las calcula proporcionales al pedido: 600 × 20,40 × 0,95 (5 %) × 1,18 = 13 721,04. Para 380: 13 721,04 × 380/600 = 8 689,99; para 220: 5 031,05. Suman exactamente el pedido.

**G4 ★★ — Los tres canales.**
*«El problema habla de TUALI, preventa y teléfono. ¿Cuáles demuestran?»*
**R:** Demostramos teléfono (PED-002, con Preventista 2) y TUALI (la tienda). El canal de preventa usa el mismo contrato I8 y no se ejecuta aparte; lo declaramos como alcance.

**G5 ★★ — Estructura del video.**
*«Las instrucciones piden 1 minuto de contexto, 3 de recorrido y 1 de resultado. ¿Cómo lo distribuyen?»*
**R:** 0:00–0:50 contexto, problema y evento; 0:50–3:00 tienda y consulta con el orquestador; 3:00–4:00 caso del examen parcial de la parada al cobro; 4:00–4:55 resultado, evidencia y decisión humana. Dura 4:55.

**G6 ★ — Pruebas y versión.**
*«¿Qué versión se entrega y cuántas pruebas pasan?»*
**R:** Agente SIE 5.2.0. 122 pruebas automáticas pasan y una (de interfaz) se omite; el caso termina en 16 de 16 conformes.

---

## H. Preguntas hipotéticas («¿qué pasaría si…?»)

**H1 ★★ — Parada más larga.**
*«Si la parada durara 192 horas en vez de 96, ¿qué cambiaría?»*
**R:** M2: 60 × 192 / 24 = 480 paquetes perdidos. La OT terminaría el 11/10 y la reposición se movería al 16/10 (S1: fin + 5). El ATP del 07/10 seguiría igual, pero el saldo prometido llegaría más tarde y el nivel de servicio bajaría.

**H2 ★★ — Pedido menor al ATP.**
*«Si el cliente pidiera 300 paquetes, ¿qué ocurre?»*
**R:** C5 pasa (300 ≤ 380): promesa completa en un solo tramo, sin aceptación parcial ni escalamiento. Un despacho, una factura.

**H3 ★★ — Lead time distinto.**
*«Si el lead time fuera de 3 días, ¿cuál sería la nueva reposición?»*
**R:** 07/10 + 3 = 10/10, y el saldo de 220 se prometería para esa fecha. Se cambia en un solo archivo de supuestos.

**H4 ★★ — Crédito al 85 %.**
*«Si la exposición fuera 85 %, ¿puede el cliente comprar?»*
**R:** Sí si no supera el 100 %, pero desde el 80 % se avisa a Créditos (F5/F8). Si el pedido la dejara por encima del límite, no se vende.

**H5 ★ — Camión más chico.**
*«Si el camión admitiera 300 paquetes, ¿cómo afecta?»*
**R:** L3 fallaría con 380: haría falta dividir el tramo en dos viajes o escalar. En la tienda, los viajes del día son ⌈paquetes ÷ capacidad⌉ con un máximo de camiones.

**H6 ★ — Cliente bloqueado.**
*«Si Los Olivos estuviera bloqueado, ¿qué respondería la tienda?»*
**R:** NO ACEPTADO, con motivo simple y el contacto de su asesor. No se crea registro de pedido.

**H7 ★ — Un séptimo agente.**
*«¿Qué se necesita para agregar un agente de producción?»*
**R:** Declararlo en la lista de agentes previstos, definir sus eventos y reglas, y agregar en la tabla de continuidad las reglas que lo conectan. El orquestador no cambia su lógica.

---

## I. IA, ética y declaración de uso

**I1 ★★ — Qué hace y qué no hace la IA.**
*«¿Qué decisiones toma la IA en su sistema?»*
**R:** Ninguna. Las decisiones salen de reglas con identificador. La IA interpreta texto libre y redacta explicaciones, y siempre con cifras verificadas. Lo expresamos así: las reglas deciden, la IA conversa y las personas aprueban.

**I2 ★★ — Uso de IA en el desarrollo.**
*«¿Usaron IA para construir el trabajo? ¿Cómo lo declaran?»*
**R:** Sí: el código y la redacción se elaboraron con asistencia de IA generativa (Claude), revisada por el equipo, y está declarado en `fuentes/DECLARACION_IA.md`. En el producto, Gemini es opcional.

**I3 ★ — Datos y seguridad.**
*«¿Hay datos privados o contraseñas en la entrega?»*
**R:** No. Los datos son sintéticos y las cuentas de prueba, ficticias; las claves se guardan con PBKDF2-SHA256 y sal. La clave de Gemini va solo en un `.env` local, fuera del ZIP y del repositorio.

---

## J. Contribución personal (cada uno debe poder explicar lo suyo)

| Integrante | Qué hizo y dónde se ve | Minuto del video |
|---|---|---|
| Salvador | Arquitectura e implementación de agentes, orquestador, tienda, consulta y asistente; reglas M/S/L/F/K/O; pruebas | 0:00–0:50 y 4:40–4:55 |
| José | Recorrido O2C y escenario de quiebre del examen parcial (ATP 380 de 600) | 1:55–3:00 |
| Gianmarco | Contrato CRM–ERP y validaciones C1–C5; evidencia 16 de 16 | 0:50–1:55 y 4:00–4:15 |
| David | Recomendación, fuentes e IA del examen parcial; correcciones v5.2 de la tienda | 3:00–4:00 y 4:15–4:40 |

**J1 ★★ — «Explique con sus palabras la parte del video en que usted habló y qué regla muestra.»** Responde con el minuto, el ID que se ve en pantalla y una regla.
**J2 ★ — «Si mañana cambiara una regla de su proceso, ¿en qué parte de la carpeta la modificaría y qué se vería en el caso?»** Las reglas están en `procesos/REGLAS_FINAL.md` y los supuestos en `producto/sie/supuestos.py`; el cambio se vería al ejecutar `python -m sie caso`.

---

## K. Técnicas (poco probables: el examen dice que no se defiende programación)

**K1 ★ — ¿Dónde queda el registro de cada paso?** En la bitácora, ligada a un identificador de ejecución (run); se consulta con `python -m sie bitacora --run <run>`.
**K2 ★ — ¿Con qué se construyó?** Python estándar, SQLite para el ERP y el CRM simulados y una aplicación web local. No requiere dependencias para la app ni el caso.
**K3 ★ — ¿Por qué reglas fijas y no un modelo que decida?** Porque cada decisión debe ser auditable, repetible y explicable con una regla y un ID.

---

## Antes de entrar

1. Cada uno memorice: la tarjeta de cifras, las reglas O1–O5 y qué decide una persona.
2. Si te preguntan algo que no recuerdas exacto, responde con el ID y la regla («eso lo decide F6; en el caso, el abono del 24/10») y di quién decide.
3. Si te preguntan por algo que no hacemos (SAP real, datos reales de ACL), dilo claro: es simulado y sintético.
4. Practiquen cronometrando 75 s, de a dos, con repregunta de 30 s.
