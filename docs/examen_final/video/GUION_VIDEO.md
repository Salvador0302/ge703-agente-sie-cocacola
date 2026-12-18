# Guion del video del examen final · G2 Coca-Cola · 4:55

**Archivo a entregar:** `GE703_EF_Video_G2_CocaCola.mp4` (máximo 5:00).

**La imagen ya está hecha.** `GE703_EF_Video_G2_CocaCola_SIN_VOZ.mp4` es la grabación de la app real (4:55), con el nombre de quien habla abajo a la izquierda. **Solo falta la voz de cada integrante.** Para ensayar y grabar, usen `GE703_EF_Video_G2_ENSAYO_con_guion.mp4`: es el mismo video con el texto del guion en pantalla, al ritmo exacto.

| Tramo | Quién | Pantalla | Duración |
|---|---|---|---|
| 1 · 0:00–0:50 | Salvador | Portada y luego inicio de sesión de la app | 50 s |
| 2 · 0:50–1:55 | Gianmarco | Tienda del cliente: pedido de 600 y respuesta de los agentes | 65 s |
| 3 · 1:55–3:00 | José | Consulta de pedidos: orquestador y seis agentes | 65 s |
| 4 · 3:00–4:00 | David | Demo del caso: de la entrega al cobro y al CEO | 60 s |
| 5 · 4:00–4:15 | Gianmarco | Evidencia verificable | 15 s |
| 6 · 4:15–4:40 | David | La decisión es de una persona | 25 s |
| 7 · 4:40–4:55 | Salvador | Tienda: asistente con Gemini | 15 s |

Rúbrica: 0:00–1:00 empresa, problema, evento y resultado esperado · 1:00–4:00 recorrido entre todos los agentes y el orquestador · 4:00–5:00 resultado, evidencia y decisión humana.

## Cómo grabar la voz (cada uno, unos 15 minutos)

1. Abran el video de **ENSAYO** y vayan a su tramo (los minutos están en la tabla).
2. Lean su texto en voz alta dos veces mirando el video, hasta que su voz acompañe a lo que pasa en pantalla.
3. Graben con el celular (Grabadora o nota de voz de WhatsApp), en un lugar sin ruido y a un palmo del micrófono. **Reproduzcan el video de ensayo en la PC con el sonido apagado y lean mientras lo ven**, para mantener el ritmo.
4. Un audio por tramo, con este nombre: `tramo1_salvador`, `tramo2_gianmarco`, `tramo3_jose`, `tramo4_david`, `tramo5_gianmarco`, `tramo6_david`, `tramo7_salvador` (cualquier formato: .m4a, .mp3, .ogg, .opus).
5. Si se pasan unos segundos del tiempo de su tramo, no importa: al unir, se recortan los silencios y, si hace falta, se acelera un poco (máx. 8 %). Si se pasan mucho, hablen un poco más rápido; no cambien las cifras.
6. Manden los 7 audios a Salvador. Se unen con `python docs/examen_final/video/armar_video_final.py <carpeta_de_audios>` (necesita ffmpeg) o se los pasa a Claude para que los una.

Sobre la fecha: la tienda usa la fecha de hoy (el video se grabó con el viernes 18/12/2026); el caso integrado del examen parcial conserva sus fechas de octubre. Antes del tramo 2 se registraron en la tienda cinco compras del día de otros clientes (sin Inca Kola 500 ml) para que el ranking del mes no esté vacío.

Sobre la IA en el video: los tramos 1 a 6 se grabaron sin clave de Gemini, por eso arriba dice «Sin API key · modo reglas»; las decisiones y cifras son las mismas porque las toman las reglas. El tramo 7 muestra la respuesta real que dio Gemini (`gemini-2.5-flash`) en la PC de Salvador el 18/12, con la versión 5.2 y el mismo estado de la tienda, a la pregunta «¿Qué es lo más vendido?» de Bodega Don Lucho. En esa PC, el pedido de Los Olivos con Gemini dio las mismas fechas e importes que en el video. Si preguntan, esa es la explicación.

---

## Tramo 1 · Salvador · 0:00–0:50

**En pantalla:** la portada del video (5 s) y luego la página de inicio de sesión.

> Somos el grupo dos de Sistemas Integrados Empresariales. Trabajamos Coca-Cola en el Perú, a través de Arca Continental Lindley, en el canal tradicional: bodegas y mayoristas que piden por la app TUALI, al preventista o por teléfono.
>
> El problema: cuando falta stock, por ejemplo por una parada de mantenimiento, eso llega hasta el cliente. Si nadie lo conecta, se promete lo que no hay, y la venta se factura y se cobra tarde.
>
> Lo mostramos en dos partes: hoy, un cliente pide en nuestra tienda y seis agentes le responden con fechas reales; y el caso del examen parcial, donde una parada de noventa y seis horas en la llenadora obliga a entregar en dos partes, que seguimos hasta el cobro.

---

## Tramo 2 · Gianmarco · 0:50–1:55

**En pantalla (ya grabado), en este orden:**

1. Pestaña **🛒 Soy cliente** → cuenta **Comercial Los Olivos** → **Ingresar →**. Arriba dice «Hoy: viernes 18/12/2026».
2. El ranking de ventas del mes (con las compras del día de otros clientes) y la tarjeta de **Inca Kola 500 ml** con «380 disponibles».
3. Se escribe **600** → **Revisar mi pedido** → **✔ Confirmar pedido** → animación de los seis agentes.
4. «Te proponemos 2 entregas»: 380 el lunes 21/12 y 220 el miércoles 23/12 → **✔ Aceptar estas fechas** → «Pedido confirmado».

> Entro como el cliente, Comercial Los Olivos, con su celular y su clave. La tienda trabaja con la fecha de hoy, viernes dieciocho de diciembre. Le muestra su precio con cinco por ciento de descuento, el ranking de ventas del mes y lo disponible hoy en el centro de distribución: de Inca Kola quinientos mililitros hay trescientos ochenta.
>
> Pido seiscientos y confirmo. El pedido recorre los seis agentes: comercial lo valida con el ERP, mantenimiento revisa paradas, cadena de suministro ve de dónde sale cada paquete, logística arma el despacho, finanzas revisa el crédito y el CEO responde.
>
> La respuesta: no se puede entregar todo en una fecha; le proponen trescientos ochenta el lunes veintiuno y doscientos veinte el miércoles veintitrés, con la próxima reposición. La decisión es del cliente. Acepto, y recién ahí el ERP crea el pedido.

---

## Tramo 3 · José · 1:55–3:00

**En pantalla (ya grabado):**

1. **Salir** → **🧭 Equipo interno** → **gerencia** → **Ingresar →** → **📋 Consulta de pedidos**.
2. **⚡ Último pedido** abre el de Comercial Los Olivos.
3. La tabla **🔎 Trazabilidad: qué se le consultó a cada agente**, fila por fila, y al final el detalle del **CEO**.

> Ahora entro como equipo interno y abro la consulta de pedidos: están todos, del más reciente al más antiguo. Con «Último pedido» abro el de Los Olivos. Esta tabla es la trazabilidad: qué se le consultó a cada agente, quién preguntó y qué respondió. El orquestador no decide el negocio: pasa el expediente con sus reglas, de la O6 a la O11.
>
> Comercial: el ERP solo confirma trescientos ochenta. Mantenimiento: hoy ninguna parada afecta al producto. Cadena de suministro: cuatrocientos dos físicos menos veintidós reservados, trescientos ochenta; y los doscientos veinte se respaldan con la reposición del veintitrés, que trae doscientos cuarenta con cupo libre. Logística: un camión cada día, llegada a las siete y veinte. Finanzas: el crédito queda en sesenta y nueve por ciento del límite. Y el CEO solo propone porque todos están conformes.

---

## Tramo 4 · David · 3:00–4:00

**En pantalla (ya grabado):**

1. **← Demo de los agentes** → **Recorrido normal** → **▶ Ejecutar los agentes**.
2. El **Recorrido de los agentes** avanza del paso 1 al 12 (parada, reposición, pedido, entregas, facturas, abonos, CEO).
3. Termina en **Resultado del caso**.

> Ahora el caso del examen parcial, donde el faltante tiene una causa de planta. El tres de octubre, la orden de trabajo ciento siete para la llenadora noventa y seis horas: doscientos cuarenta paquetes menos, y la reposición pasa al doce. El pedido telefónico PED-002 de Los Olivos recibe la misma promesa en dos entregas.
>
> Logística entrega trescientos ochenta el nueve, con prueba de entrega; finanzas factura solo lo entregado: ocho mil cuatrocientos quince soles. El doce llega la reposición y se entregan los doscientos veinte restantes, con su segunda factura. Los dos abonos se concilian por referencia e importe, y el CEO recibe el caso: sesenta y tres por ciento a tiempo y la causa raíz en la parada.

---

## Tramo 5 · Gianmarco · 4:00–4:15

**En pantalla:** bajar a **Evidencia verificable** (la fila del examen parcial frente a la que crearon los agentes).

> La evidencia: una sola ejecución, guardada en la bitácora, coincide en dieciséis de dieciséis verificaciones con el modelo del examen parcial y con nuestro cálculo a mano.

---

## Tramo 6 · David · 4:15–4:40

**En pantalla:** sección **La decisión es de una persona** (opciones A, B y C). No hacer clic en decidir.

> La decisión no la toma el agente: es de la Gerencia de Operaciones. El CEO recomienda la opción A: producir antes doscientos cuarenta paquetes en cada parada de un activo crítico, por unos diecisiete soles, frente a mil ciento veinte soles de margen en riesgo.

---

## Tramo 7 · Salvador · 4:40–4:55

**En pantalla:** tienda de **Bodega Don Lucho**: se abre **💬**, se pregunta «¿Qué es lo más vendido?» y Gemini responde.

> El cliente también tiene un asistente con inteligencia artificial que responde con sus propios datos, pero no confirma pedidos ni fechas. Las reglas deciden, la IA conversa y las personas aprueban. Gracias.

---

## Coherencia con el informe y la carpeta

- Cifras de los tramos 2 y 3: `tienda.detalle_pedido("WEB-0001")` tras `reiniciar_portal.bat` (pruebas en `pruebas/aceptacion/test_portal.py`). Figuras 3 y 4 del informe.
- Cifras del tramo 4: `python -m sie caso` (16 de 16 conformes). Secciones 5 y 6 del informe.
- La grabación se hizo con `grabar_tramos.py` y `grabar_tramo7.py` (app real en un navegador automático, tiempos exactos); el video base anterior (`generar_video.py`, sin la tienda) queda solo como respaldo.
