# Guion del video del examen final · G2 Coca-Cola · 4:55

**Archivo a entregar:** `GE703_EF_Video_G2_CocaCola.mp4` (máximo 5:00). Se graba la **app real** en pantalla (versión 5.1: tienda del cliente, consulta de pedidos y demo del caso) mientras cada integrante narra su tramo. Mismos minutos que el informe (sección 2).

| Tramo | Quién | Pantalla | Duración |
|---|---|---|---|
| 1 · 0:00–0:50 | Salvador | Inicio de sesión de la app | 50 s |
| 2 · 0:50–1:55 | Gianmarco | Tienda del cliente: pedido de 600 y respuesta de los agentes | 65 s |
| 3 · 1:55–3:00 | José | Consulta de pedidos: orquestador y seis agentes | 65 s |
| 4 · 3:00–4:00 | David | Demo del caso: de la entrega al cobro y al CEO | 60 s |
| 5 · 4:00–4:15 | Gianmarco | Evidencia verificable | 15 s |
| 6 · 4:15–4:40 | David | La decisión es de una persona | 25 s |
| 7 · 4:40–4:55 | Salvador | Tienda con el asistente 💬 abierto | 15 s |

Rúbrica: 0:00–1:00 empresa, problema, evento y resultado esperado · 1:00–4:00 recorrido entre todos los agentes y el orquestador · 4:00–5:00 resultado, evidencia y decisión humana.

## Antes de grabar (una sola vez)

1. En la PC de Salvador: `git pull` en la carpeta del repo.
2. Revisar que exista el `.env` con `GEMINI_API_KEY` (arriba en la app debe decir que la IA está activa, no «modo reglas»).
3. Cerrar cualquier ventana negra de la app → doble clic en **`reiniciar_portal.bat`** → doble clic en **`abrir_app.bat`**. Así el pedido de Los Olivos sale como **WEB-0001** y crea **PED-101**, igual que en el informe.
4. Navegador en pantalla completa (F11), zoom 90 %, sin notificaciones. Grabar con **Win + Alt + R** (Xbox Game Bar) o con OBS, en 1080p.
5. Grabar **un archivo por tramo**: el que habla hace los clics mientras narra (o uno maneja el mouse y el otro habla). Si alguien se equivoca, se repite solo su tramo.
6. Unir los 7 tramos en **Clipchamp** en orden, cortar silencios del inicio y del final de cada uno, revisar que dure **menos de 5:00** y exportar 1080p como `GE703_EF_Video_G2_CocaCola.mp4`.

Ritmo: unas 2,3 palabras por segundo. Ensayen cada tramo una vez con cronómetro; si se pasan, hablen un poco más rápido, no cambien las cifras.

---

## Tramo 1 · Salvador · 0:00–0:50

**Pantalla:** la página de inicio de sesión (con la animación de fondo). No hacer clic.

> Somos el grupo dos de Sistemas Integrados Empresariales. Trabajamos Coca-Cola en el Perú, a través de Arca Continental Lindley, en el canal tradicional: bodegas y mayoristas que piden por la app TUALI, al preventista o por teléfono.
>
> El problema: una parada de mantenimiento llega hasta el cliente. Si nadie lo conecta, se promete lo que no hay, y la venta se factura y se cobra tarde.
>
> Nuestro caso: el 3 de octubre empieza la orden de trabajo ciento siete, noventa y seis horas de parada en la llenadora. El 7, Comercial Los Olivos pide seiscientos paquetes de Inca Kola.
>
> Esperamos tres cosas: una respuesta realista en el momento, entregas facturadas y cobradas, y una decisión clara para la gerencia.

---

## Tramo 2 · Gianmarco · 0:50–1:55

**Pantalla y clics, en este orden:**

1. Pestaña **🛒 Soy cliente** → tocar la cuenta **Comercial Los Olivos** (999333444 / demo123) → **Ingresar →**.
2. Mostrar un momento el ranking y la tarjeta de **Inca Kola 500 ml** (precio, etiqueta de ventas, «380 disponibles»).
3. En Inca Kola 500 ml escribir **600** → **Revisar mi pedido** → **✔ Confirmar pedido**.
4. Dejar que corra la animación de los seis agentes.
5. Cuando aparezca «Te proponemos 2 entregas», pasar el mouse por las dos entregas → **✔ Aceptar estas fechas** → se ve «Pedido confirmado».

> Entro como el cliente, Comercial Los Olivos, con su celular y su clave. La tienda le muestra su precio mayorista con cinco por ciento de descuento, qué productos se venden más y lo disponible hoy en el centro de distribución: de Inca Kola quinientos mililitros hay trescientos ochenta.
>
> Pido seiscientos y confirmo. Ahora el pedido recorre los seis agentes: comercial lo valida con el ERP, mantenimiento revisa paradas, cadena de suministro ve de dónde sale cada paquete, logística arma el despacho, finanzas revisa el crédito y el CEO responde.
>
> La respuesta: no se puede entregar todo en una fecha por la parada de mantenimiento; le proponen trescientos ochenta el viernes nueve y doscientos veinte el lunes doce. La decisión es del cliente. Acepto, y recién ahí el ERP crea el pedido.

---

## Tramo 3 · José · 1:55–3:00

**Pantalla y clics:**

1. **Salir** → pestaña **🧭 Equipo interno** → **gerencia / sie2026** → **Ingresar →**.
2. Arriba, **📋 Consulta de pedidos** → clic en **WEB-0001 · Comercial Los Olivos** (el primero de la lista).
3. Mostrar la respuesta al cliente → bajar hasta la franja **Orquestador · O6 … O11** y los seis agentes.
4. Clic en **Mantenimiento**, luego en **Cadena de suministro**, luego en **CEO** (mientras lo menciona).

> Ahora entro como equipo interno y abro la consulta de pedidos: están todos, del más reciente al más antiguo. Elijo el de Los Olivos. Arriba, la respuesta exacta que recibió el cliente; abajo, cómo se construyó.
>
> El orquestador no decide el negocio: pasa el expediente de un agente a otro con sus reglas, de la O6 a la O11. Mantenimiento encontró la orden ciento siete: doscientos cuarenta paquetes sin producir hasta el doce de octubre. Cadena de suministro calculó cuatrocientos dos físicos menos veintidós reservados: trescientos ochenta; y respaldó los doscientos veinte restantes con la reposición del doce, que tiene cupo libre. Logística: un camión cada día, llegada a las siete y veinte. Finanzas: el crédito queda en sesenta y nueve por ciento del límite. Y el CEO solo propone porque las cinco áreas están conformes y cubren los seiscientos.

---

## Tramo 4 · David · 3:00–4:00

**Pantalla y clics:**

1. Arriba, **← Demo de los agentes** → **Recorrido normal** → **▶ Ejecutar los agentes**.
2. Ir bajando por **Recorrido de los agentes** mientras narra los pasos 5 a 12 (entregas, facturas, abonos, CEO).
3. Terminar en **Resultado del caso**.

> Después de aceptar, el pedido tiene que entregarse y cobrarse. Lo mostramos en el caso integrado, que reproduce el mismo faltante con el pedido telefónico PED-002 del examen parcial, por trece mil doscientos ochenta y siete soles.
>
> Logística entrega trescientos ochenta el nueve, con prueba de entrega firmada. Finanzas factura solo lo entregado: ocho mil cuatrocientos quince soles, que vencen el veinticuatro. El doce llega la reposición, cadena la recibe y logística entrega los doscientos veinte restantes: segunda factura por cuatro mil ochocientos setenta y dos soles. Llegan los dos abonos del banco y se concilian por referencia e importe.
>
> Con el pedido cobrado, el orquestador pasa el caso al CEO: sesenta y tres por ciento a tiempo, tres días de venta diferida y la causa raíz en la parada.

---

## Tramo 5 · Gianmarco · 4:00–4:15

**Pantalla:** bajar a **Evidencia verificable** (la fila del examen parcial frente a la que crearon los agentes).

> La evidencia: una sola ejecución, guardada en la bitácora, coincide en dieciséis de dieciséis verificaciones con el modelo del examen parcial y con nuestro cálculo a mano.

---

## Tramo 6 · David · 4:15–4:40

**Pantalla:** sección **La decisión es de una persona** (opciones A, B y C). No hacer clic en decidir.

> La decisión no la toma el agente: es de la Gerencia de Operaciones. El CEO recomienda la opción A: producir antes doscientos cuarenta paquetes en cada parada de un activo crítico, por unos diecisiete soles, frente a mil ciento veinte soles de margen en riesgo.

---

## Tramo 7 · Salvador · 4:40–4:55

**Pantalla:** grabarlo antes o después, como cliente **Bodega Don Lucho** (999111222 / demo123): abrir **💬** y preguntar «¿Qué es lo más vendido?»; que se vea la respuesta.

> El cliente también tiene un asistente con inteligencia artificial que responde con sus propios datos, pero no confirma pedidos ni fechas. Las reglas deciden, la IA conversa y las personas aprueban. Gracias.

---

## Si algo sale distinto en pantalla

- **El pedido no sale como WEB-0001 o ya no hay cupo para los 220:** la tienda tenía pedidos anteriores. Cerrar la app, `reiniciar_portal.bat`, abrir de nuevo y repetir el tramo 2.
- **Con la IA activa, el texto de un agente está redactado distinto:** es normal (la IA redacta); las cifras y las reglas son las mismas porque las deciden las reglas. No cambien el guion.
- **La app dice «modo reglas»:** falta el `.env` o la clave; igual funciona todo, pero el tramo 7 se verá con el asistente de reglas.

## Coherencia con el informe y la carpeta

- Cifras de los tramos 2 y 3: `tienda.detalle_pedido("WEB-0001")` tras `reiniciar_portal.bat` (pruebas en `pruebas/aceptacion/test_portal.py`). Figuras 3 y 4 del informe.
- Cifras del tramo 4: `python -m sie caso` (16 de 16 conformes). Secciones 5 y 6 del informe.
- El video base anterior (`generar_video.py`, sin la tienda) queda solo como respaldo.
