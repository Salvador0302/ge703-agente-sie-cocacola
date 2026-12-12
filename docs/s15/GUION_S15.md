# Semana 15 · Demostración grupal del agente · G2 Coca-Cola / ACL

**Sábado 12/12/2026 · 8 min de demo + 3 min de preguntas + 1 min de cambio.** Rúbrica: 5 criterios de 1 punto (proceso y decisión, datos y trazabilidad, caso normal, excepción y control, evidencia verificable). El puntaje (1 a 5) es la **participación** que se suma a la nota del examen final.

## La idea en una frase

> El **agente de finanzas operativas** decide si una entrega se puede facturar y si un abono del banco se puede aplicar; cuando falta la prueba de entrega o la referencia, **bloquea y escala a una persona**. Así la venta solo se convierte en cuenta por cobrar (y luego en caja) cuando hay evidencia.

Es exactamente el ejemplo de la guía de la S15 («una factura lista para emitir y otra bloqueada… o un abono conciliable y otro sin referencia») y continúa el caso de toda la carrera: el pedido **PED-002** de Comercial Los Olivos que nació del ATP parcial por la parada de la llenadora (PC3).

## Qué tener abierto ANTES de empezar (a las 9:30)

1. **Terminal** en la carpeta `producto` del agente:
   ```powershell
   cd "D:\USER\MALKU\Desktop\SIE\EF_Agente_SIE_G2\producto"
   python -m sie diagnostico
   ```
   Debe terminar en «Todo listo para la demo». Si `python` no existe, use `py -3.11 -m sie diagnostico`.
2. **Navegador** con el informe visual (ya generado, funciona sin internet):
   `D:\USER\MALKU\Desktop\SIE\EF_Agente_SIE_G2\pruebas\evidencia_final\caso_PED-002_normal.html`
   y en otra pestaña `caso_PED-002_sin-pod.html`.
3. **Respaldo** si algo falla: los `.txt` y las capturas de `pruebas/evidencia_final/` (misma salida, con versión y run).
4. Letra de la terminal grande (Ctrl + rueda) y ventana maximizada.

## Roles (2 fijos; si llegan los 4, se reparten)

| Rol de la guía | 2 integrantes | 4 integrantes |
|---|---|---|
| Coordinación y explicación del proceso | **Salvador** | Salvador |
| Ejecución del agente | **Integrante 2** | Integrante 2 |
| Verificación de datos (esperado vs observado) | Salvador | Integrante 3 |
| Evidencia (informe visual y bitácora) | Integrante 2 | Integrante 4 |

## Guion minuto a minuto (8 min)

### 0:00 – 1:30 · Proceso y decisión (criterio 1) — Salvador, con el informe visual en pantalla
- «Somos G2, Coca-Cola a través de Arca Continental Lindley, canal tradicional. Nuestro caso es un pedido real del modelo: **PED-002**, 600 paquetes de Inca Kola 500 ml para Comercial Los Olivos, por **S/ 13 287,74**.»
- Señalar el diagrama: «Seis agentes coordinados por un orquestador. Hoy mostramos el **agente de finanzas operativas**, el quinto.»
- «**Decisión que apoya:** ¿se emite la factura de esta entrega? y ¿se aplica este abono a esta factura? **Quién la toma:** si todo cumple, el agente la ejecuta con las reglas; si no, **Facturación** o **Tesorería** decide. **Conexión con el proceso:** recibe la entrega de logística (con su POD) y alimenta cuentas por cobrar; el pedido cobrado pasa al agente CEO.»
- Efecto financiero: «Sin factura no hay cuenta por cobrar, y sin conciliar no hay caja aplicada. Es lo que vimos en la S14 con Alicorp: vender más no es cobrar más.»

### 1:30 – 3:30 · Caso normal (criterios 2 y 3) — Integrante 2 ejecuta, Salvador narra
```powershell
python -m sie caso --agente finanzas_operativas
```
Leer en pantalla, con los IDs:
- **Paso 1 · 09/10 · FAC-002.** F1 ✔ «ENT-002 Confirmada con **POD-002**» → F2 ✔ «380 × S/ 20,40 − 8 % = base 7 131,84 + IGV 1 283,73 = **S/ 8 415,57**» → F4 vence **24/10** (15 días de crédito de CLI-002) → F5 exposición **66 %** del límite de S/ 20 000 (umbral 80 %).
- **Paso 2 · 12/10 · FAC-002-2** por **S/ 4 872,17**: el pedido queda facturado al 100 %, sin duplicar (F3).
- **Pasos 3 y 4 · abonos.** F6 ✔ «referencia SIM-F001-000002 → FAC-002 · saldo = abono» → aplicado. Al segundo abono el pedido queda **cobrado completo** y el orquestador pasa el caso al CEO (regla O4).
- Bajar a **«Esperado frente a observado»**: «FAC-002 total esperado **8415.57** (del Excel del examen parcial) = observado; vencimiento 2026-10-24 = observado. **16 de 16 conformes**.»

### 3:30 – 5:45 · Excepción y control (criterio 4) — Integrante 2 ejecuta
```powershell
python -m sie caso --variante sin-pod --agente finanzas_operativas
```
- «**Qué cambia:** el segundo tramo (220 paquetes) se entrega el 12/10 pero el transportista **no trae el POD firmado**.»
- **Paso 2:** F1 ✖ «ENT-002-2 Pendiente de POD sin POD: factura bloqueada» → **ESCALADO · FACTURA-BLOQUEADA** → escala a **Facturación** con fecha límite y opciones «Esperar POD» o «Emitir con aprobación de Créditos».
- «**Qué hace el agente:** no emite. **Cuándo interviene una persona:** Facturación decide; logística ya escaló al Supervisor de distribución para conseguir el POD (regla L4). Finanzas **no confía** en logística: vuelve a verificar el POD por su cuenta (segregación de funciones).»
- **Efecto financiero:** «**S/ 4 872,17** no entran a cuentas por cobrar y no se pueden cobrar: el abono del 27/10 no llega. Esperado: FAC-002-2 «ninguno» = observado. **12 de 12 conformes**.»
- Si sobra tiempo (30 s): `python -m sie caso --variante abono-sin-referencia --agente finanzas_operativas` → F6 ✖ «abono sin referencia» → **Tesorería**, con **FAC-002-2** como candidata por importe.

### 5:45 – 7:15 · Evidencia verificable (criterio 5) — Salvador
- Abrir `caso_PED-002_sin-pod.html` (o el que acaba de generar el comando: ruta que imprime al final, carpeta `salidas/`): KPIs, diagrama con logística escalada, «Por facturar (bloqueado) S/ 4 872,17», paso a paso con cada regla ✔/✖.
- Mostrar la bitácora del run (el comando lo imprime al final):
  ```powershell
  python -m sie bitacora --run <run que imprimió>
  ```
- «**Versión** Agente SIE 5.0.0 · **datos** sintéticos de `datos/seed` (los mismos del examen parcial) · **pasos para repetir:** `cd producto` y `python -m sie caso --variante sin-pod`. 103 pruebas automáticas pasan (`pruebas/evidencia_final/pytest.txt`).»

### 7:15 – 8:00 · Cierre
- «Límites: datos sintéticos, ERP y banco simulados, la firma del POD y los abonos los aporta el guion del caso. La IA generativa es opcional: solo redacta y verificamos que no invente cifras.»
- «Para el examen final mostramos el mismo PED-002 de punta a punta con los seis agentes: `python -m sie caso`.»

## Preguntas probables (3 min) y respuestas cortas

| Pregunta | Respuesta |
|---|---|
| ¿De dónde salen los datos? | Del modelo de datos del examen parcial (`datos/seed`, 24 tablas sintéticas). PED-002, ENT-002 y FAC-002 son los mismos documentos; el agente los recalcula y coinciden al céntimo. |
| ¿Por qué la factura es por entrega y no por pedido? | La condición de facturación del pedido es «Por entrega» (pedidos_cab.condicion_facturacion). Con entrega parcial se factura lo entregado: 380 el 09/10 y 220 el 12/10. |
| ¿Cómo calcula el importe? | Cantidad entregada × precio del pedido (S/ 20,40) × (1 − 8 % de descuento aprobado) = base; IGV 18 %; redondeo mitad hacia arriba como el Excel del EP. |
| ¿Por qué vence el 24/10? | Emisión 09/10 + 15 días de crédito del cliente CLI-002 (maestro de clientes). |
| ¿Qué es el POD y por qué bloquea? | Proof of delivery: la guía firmada por el cliente. Sin ella no hay evidencia de que el cliente recibió; facturar sería arriesgar un reclamo o una nota de crédito. |
| ¿El agente puede emitir igual sin POD? | No. Solo una persona (Facturación, con aprobación de Créditos) puede decidir emitir; el agente deja las opciones y la fecha límite. |
| ¿Qué pasa con un abono sin referencia? | Regla F6: no se aplica. Queda como partida no conciliada y Tesorería decide; el agente propone la factura candidata por importe (FAC-002-2). |
| ¿Qué controla F3? | Que lo facturado acumulado no supere el total del pedido y que no se duplique una factura (control de completitud). |
| ¿Qué es la exposición de crédito (F5)? | (Por cobrar + por facturar) / límite de crédito. CLI-002: 13 287,74 / 20 000 = 66 %; sobre 80 % alerta a Créditos y Cobranzas. |
| ¿Dónde está la IA? | Modo `llm` (Gemini o Claude): interpreta el pedido en texto libre y redacta las explicaciones. Las reglas deciden; si el LLM escribe una cifra que no está en los hechos, se descarta (regla ADR-001). Hoy corremos en modo reglas para que sea reproducible sin internet. |
| ¿Cómo se conecta con los demás agentes? | El orquestador: logística propone `factura` (regla O3), finanzas propone `indicadores` al CEO cuando el pedido está cobrado (O4). Un agente no puede activar a otro fuera de esa tabla. |
| ¿Qué es real y qué es simulado? | Real: la ejecución de las reglas, los cálculos y la bitácora. Sintético: los datos. Simulado: el ERP (SQLite), el banco, la firma del POD y las decisiones de las personas. |
| ¿Cuál es el efecto en la empresa? | Sin POD, S/ 4 872,17 no se facturan ni se cobran: la venta existe pero no se convierte en caja. Con el caso completo, el CEO mide 380 de 600 a tiempo (63 %) y S/ 4 872,17 diferidos 3 días. |

## Si algo falla en vivo

| Síntoma | Qué hacer (sin perder tiempo) |
|---|---|
| `python` no se reconoce | `py -3.11 -m sie caso ...` o `py -m sie caso ...` |
| Caracteres raros en la consola | Agregar `--sin-color`; la consola de Windows antigua no muestra colores |
| «database is locked» | Cerrar otra terminal o la interfaz; borrar `datos\sie.db` y repetir (se regenera) |
| Nada funciona | Mostrar `pruebas/evidencia_final/s15_finanzas_normal.txt`, `s15_finanzas_sin_pod.txt` y los HTML: misma versión, run y pasos para repetir |
