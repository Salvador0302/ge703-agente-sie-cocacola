# Guion del video del examen final · 5:00 · G2 Coca-Cola

**Archivo a entregar:** `GE703_EF_Video_G2_CocaCola.mp4` (máximo 5 minutos). Estructura de la rúbrica: 0:00–1:00 empresa, problema, evento y resultado esperado · 1:00–4:00 recorrido entre todos los agentes y el orquestador · 4:00–5:00 resultado, evidencia y decisión humana.

**Video base ya generado** (imágenes reales de la ejecución, 300 s exactos, en silencio): `GE703_EF_Video_G2_CocaCola_base.mp4` (con subtítulos de la narración) y `GE703_EF_Video_G2_CocaCola_base_sin_subtitulos.mp4`. Solo falta **grabar la voz encima**. Se regenera con `python docs/examen_final/video/generar_video.py` (requiere Playwright y ffmpeg).

## Cómo grabar la voz (Clipchamp, gratis en Windows 11)

1. Abrir Clipchamp → Crear un video nuevo → importar `GE703_EF_Video_G2_CocaCola_base.mp4` (o la versión sin subtítulos) y arrastrarlo a la línea de tiempo.
2. Cada integrante graba sus tramos (Grabar y crear → Audio, o una nota de voz del celular importada como audio). Coloca cada audio al inicio de su tramo según la tabla: cada escena dura 15 s (la decisión 20 s y el cierre 10 s).
3. Si un audio se pasa de su escena, recórtalo o acelera un poco el audio (×1,1); **no alargues el video más de 5:00**.
4. Exportar en 1080p con el nombre `GE703_EF_Video_G2_CocaCola.mp4`.
5. Opcional (suma credibilidad): reemplazar la escena 0:45–1:00 por 15 s de pantalla real ejecutando `python -m sie caso` (Win + Alt + R graba la pantalla con la Xbox Game Bar).

Consejo: lean con calma; 15 s son unas 35 palabras. Ensayen una vez con cronómetro.

## Narración por tramos

| Tiempo | Quién | Texto |
|---|---|---|
| 0:00–0:15 | **Salvador** | Somos el grupo dos. Trabajamos Coca-Cola en el Perú, a través de Arca Continental Lindley, en el canal tradicional: bodegas y mayoristas que piden por TUALI, por preventa o por teléfono. |
| 0:15–0:30 | **Salvador** | El problema: cuando una línea de producción para por mantenimiento, el impacto llega al cliente. Sin integración, el preventista promete lo que no hay y la venta se factura y se cobra tarde. |
| 0:30–0:45 | **Salvador** | El caso empieza el 3 de octubre con la orden de trabajo 107. Cuatro días después, Comercial Los Olivos pide seiscientos paquetes de Inca Kola por teléfono. |
| 0:45–1:00 | **Salvador** | Esperamos una promesa realista que el cliente acepte, entregas con evidencia facturadas y cobradas, y una decisión clara para la gerencia. Veamos cómo lo resuelven los agentes. |
| 1:00–1:15 | **José** | Uno. El 3 de octubre empieza la orden de trabajo 107: noventa y seis horas de parada en la llenadora. El agente de mantenimiento calcula doscientos cuarenta paquetes perdidos y el orquestador avisa a cadena de suministro. |
| 1:15–1:30 | **José** | Dos. Cadena de suministro mueve la reposición del 6 al 12 de octubre y detecta que el inventario no alcanza: alerta de quiebre a Planeamiento del CD. |
| 1:30–1:45 | **José** | Tres. El 7, Comercial Los Olivos pide seiscientos paquetes por teléfono. El ERP valida crédito, precio y descuento, pero el ATP es trescientos ochenta. Propone una entrega en dos partes y el caso espera a una persona. |
| 1:45–2:00 | **Gianmarco** | Cuatro. El preventista confirma que el cliente acepta. Con esa evidencia el ERP, y solo el ERP, crea el pedido dos por trece mil doscientos ochenta y siete soles. |
| 2:00–2:15 | **Gianmarco** | Cinco. Logística verifica stock, la ventana del cliente, la capacidad del camión y la prueba de entrega firmada. Entrega trescientos ochenta paquetes. |
| 2:15–2:30 | **Gianmarco** | Seis. Finanzas vuelve a revisar el POD y factura solo lo entregado: ocho mil cuatrocientos quince soles, con vencimiento el 24 de octubre. |
| 2:30–2:45 | **Gianmarco** | Siete. El 12 llega el lote reprogramado. Cadena de suministro lo recibe y libera stock para el saldo del pedido. |
| 2:45–3:00 | **David** | Ocho. Logística entrega los doscientos veinte paquetes restantes, otra vez con prueba de entrega. |
| 3:00–3:15 | **David** | Nueve. Segunda factura por cuatro mil ochocientos setenta y dos soles: el pedido queda facturado al cien por ciento, sin duplicar. |
| 3:15–3:30 | **David** | Diez. Llega el primer abono. Como la referencia y el importe coinciden con la factura, el agente lo concilia. |
| 3:30–3:45 | **David** | Once. Con el segundo abono el pedido queda cobrado y cerrado, y el orquestador pasa el caso al agente CEO. |
| 3:45–4:00 | **José** | Doce. El CEO mide el impacto: sesenta y tres por ciento a tiempo y ventas facturadas tres días tarde. Encuentra la causa raíz en la parada y propone alternativas. No decide: recomienda. |
| 4:00–4:15 | **Salvador** | Resultado: se entregaron trescientos ochenta de seiscientos a tiempo; el resto llegó tres días después. Todo se facturó y cobró: trece mil doscientos ochenta y siete soles. |
| 4:15–4:30 | **Gianmarco** | La evidencia: una sola ejecución, registrada en la bitácora, coincide en dieciséis de dieciséis verificaciones con el modelo del examen parcial y con el cálculo a mano. |
| 4:30–4:50 | **David** | La decisión es de una persona: la Gerencia de Operaciones. El agente recomienda la opción A, producir antes doscientos cuarenta paquetes en cada parada, por unos diecisiete soles, frente a mil ciento veinte de margen en riesgo. |
| 4:50–5:00 | **Salvador** | Datos sintéticos, ERP y banco simulados, reglas reales. Las reglas deciden, la IA redacta y las personas aprueban. Gracias. |

## Coherencia con el informe y la carpeta

- Los 12 pasos del minuto 1:00–4:00 siguen el mismo orden que la bitácora (el generador lo verifica y no crea el video si cambia).
- Minutos citados en el informe (sección 6): paso 3 en 1:30, paso 4 en 1:45, pasos 5–6 en 2:00–2:30, paso 9 en 3:00, pasos 10–11 en 3:15–3:45, paso 12 en 3:45, resultado desde 4:00.
