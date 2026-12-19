# Banco de preguntas para la defensa · versión 2 · EF GE703 · G2 Coca-Cola

**Sábado 19/12 · 2 minutos por persona:** 15 s de pregunta, 75 s de respuesta, 30 s de repregunta. Nadie completa la respuesta de otro.

**Cómo usar este banco.** Las respuestas son **guiones**, no textos para memorizar. Lee las ideas, entiende la lógica y dilo con tus palabras. No hace falta recordar códigos: basta con decir «la orden de trabajo de la llenadora» o «la regla de crédito».

**Las únicas cifras que vale la pena recordar:**

| Cifra | Qué es |
|---|---|
| **600** | lo que pidió el cliente (Los Olivos) |
| **380** | lo que había disponible para prometer |
| **220** | el saldo, que llega después con la reposición |
| **240** | los paquetes que no se produjeron por la parada de la llenadora |
| **63 %** | lo que llegó a tiempo (380 de 600) |
| **16 de 16** | verificaciones conformes contra el examen parcial |

**Fórmula para cualquier respuesta:** *qué pasó → qué regla se aplicó → qué salió → quién decide → a qué otro proceso afecta.*

**La frase que lo resume todo:** «Las reglas deciden, la IA conversa y las personas aprueban».

**Prioridad:** ★★★ casi seguro · ★★ probable · ★ posible.

---

## 0. Glosario de abreviaturas

| Sigla | Significa | Dicho simple |
|---|---|---|
| **ERP** | Enterprise Resource Planning | El sistema central de la empresa: pedidos, stock, facturas. En ACL sería SAP; aquí está simulado |
| **CRM** | Customer Relationship Management | El sistema de clientes: quién es, qué cotización tiene, qué pidió |
| **ATP** | Available to Promise | Lo que puedo prometer: lo que hay menos lo que ya está apartado |
| **OT** | Orden de trabajo | La orden de mantenimiento (aquí, la parada de la llenadora) |
| **CD** | Centro de distribución | El almacén desde donde salen los camiones (CD Lima Norte) |
| **POD** | Proof of Delivery | La guía firmada por el cliente: prueba de que recibió |
| **OTIF** | On Time In Full | Llegó a tiempo y completo. Aquí no se cumplió |
| **O2C** | Order to Cash | Del pedido a la caja: pedido → entrega → factura → cobro |
| **P2P** | Procure to Pay | De la compra al pago a proveedores (no entra en este caso) |
| **S&OP** | Sales and Operations Planning | El comité donde ventas y operaciones se ponen de acuerdo |
| **IGV** | Impuesto General a las Ventas | El 18 % que se suma a la factura |
| **ACL** | Arca Continental Lindley | La embotelladora de Coca-Cola en Perú |
| **TUALI** | App de pedidos de ACL | El canal digital de bodegas y mayoristas |
| **SIE** | Sistemas Integrados Empresariales | El nombre del curso y del agente |
| **IA / LLM** | Inteligencia artificial / modelo de lenguaje | Gemini o Claude: conversa y redacta, no decide |
| **API** | Interfaz de programación | Cómo el sistema se conecta a Gemini |
| **WMS / TMS** | Sistemas de almacén / de transporte | Teoría de la semana 12 |
| **DSO** | Days Sales Outstanding | Cuántos días tardo en cobrar (semana 13) |

**Códigos del caso:** PED = pedido · ENT = entrega · FAC = factura · REP = reposición · COT = cotización · CLI = cliente · PRD = producto · WEB = registro de la tienda.

**Reglas por letra:** M mantenimiento · S cadena de suministro · C validaciones del ERP · L logística · F finanzas · K agente CEO · O orquestador (continuidad entre agentes).

**Otros términos:**

| Término | Significado |
|---|---|
| Orquestador | El coordinador: decide a qué agente le toca, no decide el negocio |
| Bitácora | El registro de cada paso de cada ejecución: la evidencia |
| Run | El identificador de una ejecución completa del caso |
| Contrato I8 | La forma única en que el CRM le pasa un pedido al ERP (examen parcial) |
| Lead time | El tiempo que tarda la reposición en llegar (5 días, supuesto) |
| Stock de seguridad | El inventario extra para cubrir una parada |
| Seed | Los datos iniciales de prueba (sintéticos) |
| Preventista | El vendedor que visita a la bodega y toma pedidos |
| Canal tradicional | Bodegas y mayoristas, no supermercados |
| Sintético / simulado | Datos inventados por el grupo / sistemas imitados (no es SAP real) |

---

## 1. El caso en palabras simples (apréndelo como historia)

1. La **llenadora** de Inca Kola se para por mantenimiento programado (4 días) → se dejan de producir **240 paquetes**.
2. Eso **retrasa la reposición** que tenía que llegar al almacén.
3. Llega el cliente Los Olivos y pide **600**. Solo hay **380** disponibles.
4. El sistema **no promete a ciegas**: ofrece 380 ya y **220 cuando llegue la reposición**.
5. **El cliente acepta** (una persona decide) y recién ahí **el ERP crea el pedido**.
6. Se entrega en dos partes, **con guía firmada**, y se factura cada entrega.
7. Se cobran las dos facturas y se **concilian** con el banco.
8. El agente CEO mide: solo **63 % llegó a tiempo**. Recomienda **producir stock antes de cada parada**.
9. **La gerencia decide** si aplica esa política.

**En la tienda (lo que muestra el video, hoy):** el mismo cliente pide 600 por la app → los seis agentes revisan → le responden «380 el lunes y 220 el miércoles» → acepta → se crea el pedido. Aquí la causa no es la parada (ya pasó), sino el stock del almacén.

---

## A. Proceso y caso (I1, 8 puntos) — lo más probable

**A1 ★★★** *«¿Cuál es el evento que inicia su caso y por qué un problema de mantenimiento termina afectando al cliente y a la facturación?»*

- Arranca con una **parada programada de la llenadora**.
- Parada → no se producen 240 paquetes → la reposición al almacén llega tarde.
- Cuando el cliente pide 600, solo hay 380.
- Efecto dominó: mantenimiento → producción → inventario → promesa al cliente → entrega → factura → caja.
- *Repregunta: «¿y sin la parada?»* → el lote llegaba a tiempo y se entregaban los 600 juntos.

**A2 ★★★** *«Cuénteme el recorrido completo del caso, de principio a fin, diciendo qué agente actúa en cada paso.»*

- **Mantenimiento:** calcula cuánto se pierde y avisa.
- **Cadena de suministro:** mueve la fecha de la reposición y alerta que no alcanzará el stock.
- **Comercial + ERP:** llega el pedido, el ERP valida y ve que solo hay 380 → propone dos entregas.
- **Persona:** el cliente acepta → el ERP crea el pedido.
- **Logística:** entrega en dos partes, con guía firmada.
- **Finanzas:** factura cada entrega y concilia los cobros.
- **CEO:** mide resultados y recomienda a la gerencia.
- El **orquestador** pasa la posta entre ellos.

**A3 ★★★** *«¿Por qué el sistema dice que solo puede prometer 380 de los 600?»*

- ATP = lo que **hay físicamente** menos lo que **ya está apartado** para otros pedidos.
- Había un poco más de 400, pero 22 ya estaban reservados → quedan 380.
- La reposición que debía cubrir el resto se retrasó por la parada.

**A4 ★★★** *«¿Por qué la segunda entrega se promete en esa fecha y no antes? ¿Quién la acepta?»*

- El saldo solo se promete cuando **llega la reposición**: fin de la parada + 5 días de traslado.
- No se promete lo que no tiene respaldo.
- Una entrega partida **compromete al cliente** → necesita su aceptación.
- En el teléfono la confirma el preventista; en la tienda, el propio cliente.

**A5 ★★★** *«¿Quién crea el pedido: el agente o el ERP? ¿Por qué lo diseñaron así?»*

- **Solo el ERP crea pedidos.** El agente prepara y envía; nunca crea.
- El ERP valida cinco cosas: cliente activo, crédito, precio, descuento aprobado y stock.
- Así hay **una sola fuente de verdad** y todo queda auditable.

**A6 ★★★** *«¿Por qué se emiten dos facturas para un solo pedido?»*

- Se factura **por entrega**, y hubo dos entregas.
- Solo se factura lo entregado **con guía firmada**.
- Las dos facturas suman exactamente el pedido; nunca se factura de más.

**A7 ★★★** *«¿Cómo se conecta la entrega con la factura? ¿Qué pasa si falta la guía firmada?»*

- Logística verifica que haya stock, que llegue en el horario del cliente y que entre en el camión.
- Sin guía firmada → **no hay entrega confirmada → no hay factura**.
- Finanzas vuelve a revisar la guía antes de facturar (doble control).

**A8 ★★** *«El CEO reporta 63 % a tiempo y OTIF no cumplido. ¿Qué significa para el cliente y para la empresa?»*

- Solo 380 de 600 llegaron cuando el cliente quería.
- OTIF = a tiempo **y** completo → no se cumplió.
- Cliente: recibe incompleto. Empresa: vende igual, pero **cobra más tarde** una parte.

**A9 ★★** *«En cada proceso, ¿qué decide una persona y qué hace el agente?»*

- **Agente:** calcula, valida, registra, factura, concilia, recomienda.
- **Personas:** el jefe de mantenimiento (la parada), el planeamiento del almacén (mover stock), el preventista o cliente (aceptar la entrega partida), el supervisor (entrega sin guía), tesorería (un pago raro), la gerencia (la política).
- Regla simple: **lo que compromete al cliente o a la empresa lo aprueba una persona.**

**A10 ★★** *«¿Qué pasa si el cliente no acepta las dos entregas?»*

- No se crea pedido → no hay entrega, factura ni cobro.
- Queda registrado quién decidió y cuándo.
- Lo probamos como una variante del caso.

**A11 ★★** *«¿Dónde aparecen producción y abastecimiento en su caso?»*

- **Producción:** es la capacidad de la llenadora; la parada le quita 240 paquetes.
- **Abastecimiento:** es la reposición de planta → almacén, que se retrasa.
- Insumos (botellas, concentrado) **no cambian**, por eso no tienen agente propio.

**A12 ★★** *«¿Cuál es el problema de negocio que vienen resolviendo desde las primeras prácticas?»*

- Los pedidos por teléfono o preventa se confirmaban **a mano, sin mirar el stock real**.
- En el parcial se aprobó: **«un pedido, un contrato, tres canales»** → todo entra al ERP igual.
- El final muestra qué pasa después: entrega, factura, cobro y decisión.

**A13 ★** *«¿Qué cambiaría si la parada no fuera programada sino una falla?»*

- El agente no la procesa solo: **la escala al jefe de mantenimiento**.
- Porque no se sabe cuánto dura y el cálculo no sería confiable.

---

## B. Agentes y orquestador (I2, 5 puntos)

**B1 ★★★** *«¿Qué hace el orquestador y qué decisiones no puede tomar?»*

- Es el **coordinador**: recibe cada evento y decide **a qué agente le toca** según el tipo (una entrega va a logística).
- Pasa la posta con reglas fijas (mantenimiento → cadena, pedido → logística, entrega → finanzas, cobrado → CEO).
- Si alguien debe decidir, **pausa el caso** hasta que la persona responda.
- **No decide** montos, fechas ni aprobaciones.
- Si un agente quiere activar a otro fuera de esas reglas → **lo rechaza y lo registra**.
- *Repregunta: «¿usa IA?»* → No, es fijo y predecible. La IA está dentro de algunos agentes.

**B2 ★★★** *«¿Por qué necesitan un orquestador en vez de que los agentes se llamen entre sí?»*

- Para **controlar** el flujo: nadie se salta pasos.
- Para tener **trazabilidad**: se sabe por qué se llamó a cada agente.
- Para **pausar** cuando decide una persona.

**B3 ★★★** *«Elija un agente y explique qué recibe, qué regla aplica y qué entrega al siguiente.»* (prepara el tuyo)

- **Mantenimiento:** recibe la orden de trabajo → calcula lo que se deja de producir → avisa a cadena.
- **Cadena:** recibe ese aviso → mueve la fecha de la reposición y alerta si el stock no alcanza → al llegar el lote, lo libera para el pedido.
- **Comercial:** recibe el pedido → lo manda al ERP → si es parcial, escala a una persona.
- **Logística:** recibe cada parte del pedido → revisa stock, horario y camión → entrega con guía firmada → pasa a finanzas.
- **Finanzas:** recibe la entrega firmada → factura → revisa crédito → concilia el cobro → pasa al CEO.
- **CEO:** recibe el pedido cobrado → mide indicadores → recomienda a la gerencia.

**B4 ★★★** *«En el pedido, ¿qué hace el agente comercial y qué hace el ERP?»*

- **Agente:** interpreta el pedido y lo envía.
- **ERP:** valida y propone las dos entregas.
- **Persona:** acepta.
- **ERP:** crea el pedido.

**B5 ★★★** *«Si logística ya confirmó la entrega, ¿por qué finanzas vuelve a revisar la guía firmada?»*

- **Segregación de funciones:** quien entrega no decide si se factura.
- Es un doble control: un error de un área no pasa al siguiente.

**B6 ★★★** *«¿Qué hace el agente CEO y por qué no decide?»*

- Entra al final, cuando el pedido está cobrado.
- Mide: cuánto llegó a tiempo, cuánto se cobró tarde, cuál fue la causa y cuánto cuestan las alternativas.
- **Recomienda, no decide**: es una política que afecta a producción, almacén y mantenimiento → la decide la gerencia en el comité S&OP.

**B7 ★★** *«¿Cómo se asegura que la información pase bien de un agente a otro?»*

- Todos usan **la misma base de datos** y el **mismo número de caso**.
- Cada documento apunta al anterior: pedido → entrega → factura → cobro.
- Todo queda en la **bitácora**.

**B8 ★★** *«¿Qué pasa cuando un agente necesita que decida una persona?»*

- Deja el caso **en espera** con la causa, las opciones y el responsable.
- El orquestador no avanza hasta tener la respuesta.
- En el caso hay dos: el cliente acepta las entregas y la gerencia decide la política.

**B9 ★★** *«En la tienda, ¿en qué orden revisan los agentes el pedido y por qué?»*

- Comercial → mantenimiento (¿alguna parada afecta?) → cadena (¿hay stock?, ¿cuándo llega más?) → logística (¿cuándo y cómo entrego?) → finanzas (¿alcanza el crédito?) → CEO (arma la respuesta al cliente).
- Cada uno usa lo que dijo el anterior.
- Al final, la decisión del cliente vuelve al CEO.

**B10 ★** *«¿Qué hace la IA dentro de los agentes?»*

- **Interpreta** texto libre y **redacta** explicaciones.
- Si escribe un número que no coincide con los datos, **se descarta** su texto.
- Si falla la IA, todo sigue funcionando con reglas.

---

## C. Resultados, evidencia y decisión humana (I3, 3 puntos)

**C1 ★★★** *«¿Cómo saben que los resultados son correctos?»*

- Los comparamos con **el modelo del examen parcial**: pedido, entrega y factura coinciden al céntimo.
- Lo nuevo lo calculamos **a mano**.
- Resultado: **16 de 16** verificaciones conformes, más pruebas automáticas.
- Y cada ejecución deja su bitácora.

**C2 ★★★** *«¿Qué decisión debe tomar la gerencia y con qué criterio?»*

- Qué hacer en la **próxima parada** de una máquina crítica:
  - **A:** producir stock extra antes de la parada (lo recomendado).
  - **B:** seguir igual y aceptar entregas partidas.
  - **C:** mover las paradas a semanas de poca venta.
- Criterio: guardar stock unos días **cuesta muy poco** frente al **margen que se arriesga** perder.
- Condición: que la línea tenga capacidad libre antes de la parada.

**C3 ★★★** *«¿Qué es real, qué es sintético y qué es simulado en su trabajo?»*

- **Real:** las reglas corriendo, los cálculos, la base de datos, la tienda y la bitácora.
- **Sintético:** los datos (clientes, precios, la parada): los inventamos nosotros, no son de ACL.
- **Simulado:** el ERP y el CRM (no es SAP real), el banco, el transportista y las decisiones de las personas.

**C4 ★★★** *«¿Qué limitaciones tiene su solución?»*

- Un cliente, un producto y un almacén.
- Supuestos no medidos: el tiempo de reposición, la demanda diaria, la capacidad del camión.
- El costo de la opción A es una **estimación**, no un presupuesto.
- La tienda usa la fecha de hoy, pero el stock es el de octubre.
- Por eso el CEO **recomienda**, no decide.

**C5 ★★** *«¿Qué nos dice el 63 % sobre el problema de fondo?»*

- El problema no fue el pedido, fue **no tener stock para cubrir la parada**.
- Por eso la decisión es una **política**, no un arreglo puntual.

**C6 ★★** *«¿Es suficiente la estimación de costo para recomendar la opción A?»*

- Sirve para comparar **órdenes de magnitud**: pocos soles contra más de mil de margen.
- No incluye producir antes ni el espacio en el almacén → la gerencia debe validarlo.
- *Repregunta: «¿y horas extra?»* → es válida, no la modelamos por falta de su costo.

**C7 ★★** *«Si yo quisiera repetir su prueba, ¿qué haría?»*

- Abrir la app → entrar como Los Olivos → pedir 600 Inca Kola → aceptar.
- O correr el caso completo con un comando → termina en 16 de 16.
- La guía de la carpeta explica los pasos y cómo reiniciar la tienda.

**C8 ★** *«¿Qué pasa si la gerencia no sigue la recomendación?»*

- Nada se impone: el agente recomienda.
- Con B se repiten las entregas partidas; con C mantenimiento asume el riesgo de postergar.

---

## D. La tienda y la consulta (lo que más se ve en el video)

**D1 ★★★** *«En el video el cliente pide 600 en la tienda y le ofrecen dos entregas. ¿Cómo llegaron los agentes a esa respuesta?»*

- Mantenimiento: hoy no hay paradas que afecten.
- Cadena: en el almacén hay 380; el resto llega con la próxima reposición.
- Logística: lunes 380 y miércoles 220, un camión por día.
- Finanzas: el crédito alcanza.
- CEO: arma la propuesta → el cliente acepta → el ERP crea el pedido.

**D2 ★★★** *«¿Qué muestra la consulta interna y para qué le sirve a la empresa?»*

- Una tabla de **qué se le preguntó a cada agente y qué respondió**.
- Sirve para **auditar**: por qué se prometió eso.
- Es la prueba de que el orquestador coordinó.

**D3 ★★** *«¿Cuándo la tienda ofrece entregas partidas y cuándo no?»*

- Solo si el saldo **tiene una reposición que lo respalde**, si se puede despachar y si el crédito alcanza.
- Si algo falla → responde **«no aceptado»** con el motivo en palabras simples.

**D4 ★★** *«Si todo el caso es sobre una parada, ¿por qué en la tienda mantenimiento dice que no hay paradas?»*

- La parada fue en octubre y ya no afecta hoy.
- En la tienda la causa del faltante es el **stock del almacén**.
- Se muestran dos causas distintas que el sistema resuelve igual.

**D5 ★★** *«¿Por qué la tienda usa la fecha de hoy?»*

- Para no prometer **fechas pasadas**.
- Con un ajuste se puede volver a la fecha del examen parcial.
- Limitación: los datos de stock se quedaron en octubre.

**D6 ★** *«¿Qué puede y qué no puede hacer el chat con IA de la tienda?»*

- Responde con los datos del propio cliente (sus pedidos, lo más vendido).
- **No confirma** pedidos, fechas ni descuentos.

---

## E. Excepciones y controles

**E1 ★★★** *«¿Qué pasa si una entrega llega sin guía firmada?»*

- Logística no la confirma y avisa al supervisor.
- Finanzas **no factura**.
- Hasta regularizar, no hay cuenta por cobrar.

**E2 ★★★** *«¿Qué pasa si llega un pago sin referencia o por otro monto?»*

- **No se aplica** a ninguna factura.
- Va a **tesorería** con la factura posible para que una persona decida.

**E3 ★★** *«¿Qué controla el crédito del cliente?»*

- El ERP revisa que el pedido entre en su **límite**.
- Si pasa del 80 %, se avisa a créditos. Si supera el límite o está bloqueado, no se vende.

**E4 ★★** *«¿Qué impide facturar de más o dos veces?»*

- Una regla: lo facturado **nunca supera el pedido** ni se repite.

**E5 ★** *«¿Qué pasa si el cliente pide un descuento que nadie aprobó?»*

- El ERP lo **rechaza**. El preventista no puede dar más de lo permitido; un descuento mayor lo aprueba el supervisor.

---

## F. Teoría del curso aplicada (semanas 9 a 14)

**F1 ★★★** *«¿Qué es el ATP y por qué es clave en su caso?»*

- Lo que puedo prometer = lo que hay − lo apartado (+ lo que llega seguro).
- Antes se prometía **sin mirar** → se prometían 600 sin tenerlos.

**F2 ★★★** *«Ubique en su caso las etapas de pedido a cobro (O2C).»*

- Pedido → entrega con guía → factura → cobro conciliado.
- Cada etapa tiene **su propia evidencia**.

**F3 ★★** *«En clase vimos que se puede vender más y tener menos caja. ¿Cómo se ve eso en su caso?»*

- Alicorp: vendió más, pero generó menos efectivo porque pagó más a proveedores.
- Aquí: el pedido es la misma venta, pero una parte se **cobra más tarde** por la entrega partida.
- Vender no es cobrar.

**F4 ★★** *«¿Qué es el cotejo de tres vías y a qué se parece en su caso?»*

- Para pagarle a un proveedor se comparan **orden, recepción y factura**.
- Si me facturan más de lo que recibí, no pago hasta aclarar.
- En nuestro caso (ventas) es igual: **no facturo más de lo entregado con guía**.

**F5 ★★** *«Según la semana 12, ¿por qué una carga que entra en el camión puede igual fallar?»*

- Caber no basta: hay que revisar **horario del cliente**, stock disponible y prueba de entrega.
- Eso hace nuestro agente de logística.

**F6 ★★** *«¿Qué controles internos tiene su caso?»*

- **Separación de funciones:** uno entrega, otro factura, otro concilia.
- **Aprobaciones humanas.**
- **Límites automáticos** (crédito, no facturar de más).
- **Bitácora.**

**F7 ★** *«¿Qué es el S&OP y dónde aparece?»*

- El comité donde ventas, producción y mantenimiento se ponen de acuerdo.
- Ahí la gerencia decide la política de paradas con lo que le entrega el CEO.

**F8 ★** *«El caso Asda: el pedido confirmado que no se pudo atender. ¿Qué lo evita en su sistema?»*

- No se confirma nada **sin revisar stock, entrega y crédito antes**.
- Si no alcanza, se propone una entrega partida en vez de prometer de más.

---

## G. Preguntas trampa (lo que una IA detecta al comparar los entregables)

**G1 ★★★** *«En el informe aparecen dos pedidos del mismo cliente, uno de octubre y otro de diciembre. ¿Es el mismo caso?»*

- Es el mismo cliente pidiendo lo mismo **por dos canales**: teléfono (examen parcial) y tienda (hoy).
- Cambian la **causa** (parada o stock), el **canal** y el **descuento**.
- Se muestran los dos porque el parcial pedía «un pedido, un contrato, tres canales».

**G2 ★★★** *«Si estamos en diciembre, ¿por qué el almacén tiene el mismo stock que en octubre?»*

- Es una **limitación declarada**: los datos de prueba se cortaron en octubre.
- La tienda usa la fecha de hoy, pero no simula los días intermedios.
- Lo importante es que las reglas corren de verdad sobre esos datos.

**G3 ★★** *«El problema habla de tres canales. ¿Cuáles demuestran?»*

- Teléfono y app (tienda). La preventa usa el mismo contrato y no se ejecuta aparte.

**G4 ★★** *«Las instrucciones piden 1 minuto de contexto, 3 de recorrido y 1 de cierre. ¿Cómo lo armaron?»*

- Primer minuto: contexto y problema.
- Del 1 al 4: tienda, consulta y el caso del parcial, de la parada al cobro.
- Último minuto: resultado y decisión.
- Total: 4:55.

---

## H. Preguntas hipotéticas («¿y si…?»)

**H1 ★★** *«¿Y si el cliente pidiera menos de lo disponible?»* → Se promete todo junto: una entrega y una factura, sin pedir aceptación.

**H2 ★★** *«¿Y si la parada durara el doble?»* → Se pierde el doble de producción y la reposición llega más tarde → peor nivel de servicio.

**H3 ★★** *«¿Y si la reposición tardara menos días?»* → El saldo se promete antes. Es un supuesto que se cambia en un solo lugar.

**H4 ★** *«¿Y si el cliente estuviera bloqueado?»* → La tienda responde «no aceptado» con el motivo y el contacto de su asesor.

**H5 ★** *«¿Y si quisieran agregar un agente de producción?»* → Se lo registra, se definen sus reglas y se agregan sus reglas de continuidad. El orquestador no cambia.

---

## I. IA y ética

**I1 ★★** *«¿Qué decide la IA en su sistema?»*

- **Nada.** Decide con reglas.
- La IA conversa y redacta.
- Si se equivoca en un número, se descarta.

**I2 ★★** *«¿Usaron IA para hacer el trabajo?»*

- Sí: para el código y la redacción, revisada por el equipo. Está declarado en la carpeta.

**I3 ★** *«¿Hay datos reales o contraseñas en la entrega?»*

- No: datos inventados, cuentas de prueba falsas, contraseñas cifradas y la clave de la IA fuera del ZIP.

---

## J. Tu parte (prepárala sí o sí)

| Integrante | Qué hizo | Su parte del video |
|---|---|---|
| Salvador | Arquitectura, agentes, orquestador, tienda y pruebas | inicio y cierre |
| José | Recorrido de pedido a cobro y el escenario del quiebre de stock | consulta y orquestador |
| Gianmarco | Contrato entre el CRM y el ERP y sus validaciones | pedido en la tienda y verificación 16 de 16 |
| David | Recomendación, fuentes, IA y correcciones de la tienda | caso del parcial y decisión humana |

**J1 ★★** *«Explique la parte del video que usted narró.»* → Qué se ve en pantalla + qué regla muestra + qué decide una persona.

---

## Antes de entrar

1. Aprende el caso como una **historia de 9 pasos** (sección 1), no como cifras.
2. Si olvidas un dato, di **qué regla o qué agente lo decide**: «eso lo controla finanzas con la regla de conciliación».
3. Si te preguntan por algo que no existe (SAP real, datos de ACL), dilo claro: **es simulado y sintético**.
4. Practiquen de a dos: uno pregunta y repregunta, el otro responde en 75 segundos.
