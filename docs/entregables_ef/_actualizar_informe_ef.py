"""Actualiza el informe del EF (v5.1): tienda del cliente, consulta de pedidos, nuevo guion del video y contribuciones.

Uso: python docs/entregables_ef/_actualizar_informe_ef.py
Lee y reescribe docs/entregables_ef/GE703_EF_Informe_G2_CocaCola.docx (luego convertir a PDF con LibreOffice).
Las figuras 3 y 4 son capturas reales de la app (docs/entregables_ef/figuras/).
"""
import copy
import sys
from pathlib import Path

import docx
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

AQUI = Path(__file__).resolve().parent
DOCX = AQUI / "GE703_EF_Informe_G2_CocaCola.docx"
FIG = AQUI / "figuras"

d = docx.Document(sys.argv[1] if len(sys.argv) > 1 else DOCX)  # partir del informe sin actualizar
ELS = list(d.element.body.iterchildren())


def par(i):
    return Paragraph(ELS[i], d)


def tabla(i):
    return Table(ELS[i], d)


def set_par(p, texto, bold_prefix=None):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(texto)


def fill_cell(cell, texto):
    partes = texto.split("\n")
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    p0 = cell.paragraphs[0]
    set_par(p0, partes[0])
    ref = p0
    for t in partes[1:]:
        nuevo = copy.deepcopy(p0._element)
        ref._element.addnext(nuevo)
        ref = Paragraph(nuevo, cell)
        set_par(ref, t)


def fila(t, i, textos):
    for j, texto in enumerate(textos):
        fill_cell(t.rows[i].cells[j], texto)


def insertar_fila(t, despues_de, textos):
    nueva = copy.deepcopy(t.rows[despues_de]._tr)
    t.rows[despues_de]._tr.addnext(nueva)
    fila(t, despues_de + 1, textos)


MODELO_P = ELS[33]  # párrafo Normal del cuerpo


def par_after(el_ref, texto, bold_prefix=None):
    nuevo = copy.deepcopy(MODELO_P)
    el_ref.addnext(nuevo)
    p = Paragraph(nuevo, d)
    set_par(p, texto, bold_prefix)
    return p


def imagen_after(el_ref, ruta, ancho_cm, pie):
    p = par_after(el_ref, "")
    p.alignment = 1
    p.add_run().add_picture(str(ruta), width=Cm(ancho_cm))
    c = par_after(p._element, pie)
    c.alignment = 1
    for r in c.runs:
        r.italic = True
        r.font.size = Pt(9)
    return c


# ------------------------------------------------------------------ portada
set_par(par(3), "Caso «De la parada de la llenadora al cobro»: seis agentes (mantenimiento, cadena de suministro, comercial, "
                "logística, finanzas operativas y CEO) coordinados por un orquestador resuelven un mismo pedido, desde una "
                "parada de mantenimiento hasta el cobro y la decisión gerencial. El cliente hace su pedido en una tienda web "
                "con inicio de sesión y recibe la respuesta de los agentes con su fecha de entrega. Todos los datos son sintéticos.")
t = tabla(4)
fill_cell(t.rows[3].cells[1], "De la parada de la llenadora al cobro · Comercial Los Olivos (CLI-002) pide 600 paquetes de Inca "
          "Kola 500 ml: por teléfono el 07/10/2026 (PED-002, caso del examen parcial) y hoy en la tienda web "
          "(registro WEB-0006 → PED-106)")
fill_cell(t.rows[4].cells[1], "GE703_EF_Video_G2_CocaCola.mp4 · GE703_EF_Agentes_G2_CocaCola.zip · repositorio "
          "github.com/Salvador0302/ge703-agente-sie-cocacola (rama main)")
fill_cell(t.rows[5].cells[1], "Agente SIE 5.2.0 · 18/12/2026 · continuidad con PC1, PC2, EP v3.0 y PC3")

# ------------------------------------------------------------------ 1. Resultado esperado
t = tabla(7)
fill_cell(t.rows[2].cells[1], "03/10/2026: empieza la OT-2026-0107 (preventivo mayor de la llenadora, 03/10 06:00 a 07/10 06:00). "
          "El 07/10, Comercial Los Olivos pide por teléfono 600 paquetes de Inca Kola 500 ml (PED-002). Hoy, el mismo "
          "cliente vuelve a pedir 600 en la tienda web (canal TUALI) y los agentes le responden con fechas desde la fecha actual.")
fill_cell(t.rows[3].cells[1], "Que el cliente reciba en el momento una respuesta realista con fecha (por teléfono, 380 el 09/10 + 220 el 12/10; "
          "en la tienda, el 18/12/2026, 380 el 21/12 + 220 el 23/12) "
          "y decida si la acepta; que cada entrega con prueba de entrega se facture y se cobre conciliada (S/ 13 287,74 en el "
          "pedido telefónico) y que la gerencia reciba indicadores y alternativas para decidir. Criterio: 16 de 16 "
          "verificaciones conformes contra el modelo del examen parcial y el cálculo a mano, y que ninguna promesa supere el stock "
          "disponible ni caiga en una fecha pasada.")

# ------------------------------------------------------------------ 2. Caso del video
set_par(par(9), "Un solo caso de negocio, de inicio a fin: la parada de la llenadora frente al pedido de 600 paquetes de Comercial "
                "Los Olivos, por dos canales del mismo contrato CRM–ERP (I8), como aprobó el comité del examen parcial («un "
                "pedido, un contrato, tres canales»). Hoy, en la tienda web, el cliente pide 600 y los seis agentes le "
                "responden con fechas desde la fecha actual (registro WEB-0006, que al aceptar crea PED-106). El 07/10/2026, "
                "por teléfono, el pedido PED-002 del examen parcial, donde la causa del faltante es la parada de la llenadora, "
                "y que el caso integrado lleva de la promesa hasta el cobro. Los mismos IDs, cifras y resultados aparecen en "
                "el video, en este informe y en la carpeta de agentes.")
set_par(par(11), "0:00–0:50 contexto, problema y evento; 0:50–1:55 hoy, el cliente pide en la tienda y los seis agentes le "
                 "responden (paso a paso en pantalla); 1:55–3:00 la consulta interna muestra la trazabilidad: qué se le "
                 "consultó a cada agente y qué respondió (orquestador O6–O11); 3:00–4:00 el caso del examen parcial, de la "
                 "parada de la llenadora al cobro y al agente CEO (pasos 1 a 12); 4:00–4:55 resultado, evidencia y decisión "
                 "humana.", bold_prefix="Minuto del video: ")

# ------------------------------------------------------------------ 4. Agentes y orquestador
nuevo = par_after(ELS[27], "Las versiones 5.1 y 5.2 agregan el canal por donde el cliente pide hoy. Al confirmar su carrito en la tienda, el "
                  "CRM arma la cotización y el orquestador lleva un «expediente» (solo IDs, cantidades, fechas e importes) por "
                  "los seis agentes con seis reglas más: O6 comercial → mantenimiento (M5: ¿hay una parada que afecte al "
                  "producto?), O7 → cadena de suministro (S6: stock = físico − reservado por otros pedidos; S7: el saldo solo "
                  "se promete si una reposición tiene cupo libre), O8 → logística (L1–L3: origen, ventana del cliente y "
                  "camiones del día), O9 → finanzas operativas (F8: crédito con alerta al 80 %; F9: una factura por entrega "
                  "con POD), O10 → CEO, que responde al cliente en lenguaje simple (K6–K9: aceptado, propuesta, no aceptado), y "
                  "O11: la decisión del cliente vuelve al CEO. La tienda trabaja con la fecha actual, de modo que ninguna promesa "
                  "cae en el pasado (con SIE_FECHA_PORTAL=examen reproduce el 07/10/2026), y su ranking de ventas es del mes "
                  "en curso. El equipo interno ve cada pedido en la Consulta de pedidos, del más reciente al más antiguo, con "
                  "una tabla de trazabilidad (qué se le consultó a cada agente, quién preguntó y qué respondió), la "
                  "conversación y el detalle de cada agente. Un asistente de compras con IA (Gemini), que también acepta voz, "
                  "atiende al cliente solo con sus datos; cada cifra se verifica y la IA no confirma pedidos, fechas ni "
                  "descuentos.", bold_prefix="Tienda del cliente y consulta. ")

# ------------------------------------------------------------------ 5. Recorrido: la tienda
p = par_after(ELS[33], "El viernes 18/12/2026, Comercial Los Olivos entra con su número (999333444) y pide 600 "
              "paquetes de Inca Kola 500 ml (registro WEB-0006; antes, otros cinco clientes habían comprado otros productos). "
              "Comercial: el ERP responde ATP-PARCIAL, 380 de 600 (O6). Mantenimiento: SIN-PARADAS, ninguna parada afecta hoy "
              "al producto (la OT-2026-0107 fue en octubre) (O7). Cadena de suministro: 402 − 22 = 380 en el CD y los 220 "
              "restantes con la próxima reposición, el 23/12, que trae 240 con cupo libre: SALDO-CUBIERTO (O8). Logística: "
              "380 el lunes 21/12 y 220 el miércoles 23/12, llegada 07:20, un camión cada día (O9). Finanzas: S/ 13 721,04 "
              "llevan la exposición al 69 % del límite de S/ 20 000; dos facturas de S/ 8 689,99 y S/ 5 031,05 (O10). CEO: "
              "PROPUESTA de dos entregas al cliente. El cliente acepta; con esa evidencia el ERP crea PED-106 (OK-PROMESA-ALT) "
              "y el CEO confirma (O11). El mismo pedido, ejecutado en la PC del equipo con Gemini, dio las mismas fechas e "
              "importes; la IA solo redactó los mensajes del comercial y del CEO (docs/examen_final/video/grabacion/). Frente a "
              "PED-002 cambian la causa (aquí, el stock del CD; allá, la parada) y el descuento (5 % de la tienda frente al 8 % "
              "que aprobó el supervisor por teléfono).",
              bold_prefix="El mismo pedido en la tienda. ")
c = imagen_after(p._element, FIG / "fig_propuesta.png", 13, "Figura 3. Respuesta que recibe el cliente en la tienda el 18/12/2026 "
                 "(captura de la app, registro WEB-0006).")
imagen_after(c._element, FIG / "fig_agentes.png", 15, "Figura 4. Consulta de pedidos: trazabilidad de WEB-0006, con lo que se le "
             "consultó a cada agente, quién preguntó y qué respondió; al hacer clic en una fila se ven sus reglas ✔/✖.")

# ------------------------------------------------------------------ 6. Resultados
t = tabla(35)
fill_cell(t.rows[1].cells[2], "Paso 3 · caso_normal.txt · video 3:17")
fill_cell(t.rows[2].cells[2], "Paso 4 · tabla final · video 3:21")
fill_cell(t.rows[3].cells[2], "Pasos 5 y 6 · video 3:26")
fill_cell(t.rows[4].cells[2], "Paso 9 · video 3:38")
fill_cell(t.rows[5].cells[2], "Pasos 10 y 11 · video 3:42")
fill_cell(t.rows[6].cells[2], "Paso 12 · informe HTML · video 3:49 y 4:15")
insertar_fila(t, 1, ["En la tienda, hoy (18/12): propuesta de 380 el 21/12 + 220 el 23/12 y pedido creado solo si el cliente acepta",
                     "PROPUESTA → ACEPTADO · PED-106 por S/ 13 721,04 (5 % de la tienda); igual con Gemini en la PC",
                     "Figuras 3 y 4 · trazabilidad en la consulta · test_portal.py · pedido_gemini_pc_18dic.json · video 0:50–3:00",
                     "Por la app el cliente recibe en segundos una promesa honesta con fechas desde hoy, sin llamar"])

# ------------------------------------------------------------------ 7. Fuentes
t = tabla(42)
insertar_fila(t, len(t.rows) - 1, ["Tienda y cuentas de prueba (producto/sie/portal/, datos/portal_sie.sqlite3) · 12/2026",
                                   "Sintético (cuentas ficticias)", "Inicio de sesión de 12 clientes y 2 usuarios internos, "
                                   "pedidos de la tienda, ranking de ventas del mes en curso", "Fecha de negocio = fecha actual (SIE_FECHA_PORTAL=examen reproduce el "
                                   "07/10/2026); el seed está cortado al 07/10/2026, por eso el stock físico es el de esa fecha; "
                                   "claves con PBKDF2-SHA256 y sal; la base no va en el ZIP y se crea al abrir la app"])
set_par(par(43), "Ejecución real: las reglas de los seis agentes, el orquestador, los cálculos, la base SQLite, la tienda con "
                 "inicio de sesión y la bitácora de cada corrida (16 de 16 verificaciones conformes y 122 pruebas automáticas). "
                 "Simulación: ERP SAP ECC y CRM sobre SQLite, banco, transportista, la llegada de la reposición y las "
                 "decisiones humanas. Resultados esperados: tomados del examen parcial y calculados a mano. Uso de IA: el código "
                 "y la redacción se elaboraron con asistencia de IA generativa (Claude), revisada por el equipo; en el producto, "
                 "Gemini interpreta el pedido, redacta las explicaciones y atiende el chat del cliente, siempre con cifras "
                 "verificadas y con respuesta de reglas si falla (fuentes/DECLARACION_IA.md). Limitaciones: un CD, seed cortado al "
                 "07/10/2026 (la tienda no simula los días entre esa fecha y hoy), sin costos reales de ACL; las alternativas del CEO son órdenes de magnitud para decidir, no un "
                 "presupuesto. La carpeta incluye tres variantes del caso (entrega sin POD, abono sin referencia y rechazo del "
                 "cliente) y, en la tienda, clientes que muestran el no aceptado por crédito y por alta pendiente.")

# ------------------------------------------------------------------ 8. Contribuciones
t = tabla(45)
fila(t, 1, ["Barrionuevo Gutierrez, Salvador Jhou (líder)",
            "Arquitectura e implementación de los seis agentes, el orquestador, la tienda, la consulta y el asistente con IA; "
            "reglas M/S/L/F/K/O; pruebas; consolidación del informe. En el video: contexto (0:00–0:50) y cierre (4:40–4:55)",
            "producto/sie/, procesos/REGLAS_FINAL.md, commits de la rama main"])
fila(t, 2, ["Cornejo Palomino, José Julián",
            "Recorrido O2C y escenario de quiebre del examen parcial (Los Olivos, ATP 380 de 600), que es la base del caso. "
            "En el video: la consulta de pedidos, el orquestador y los seis agentes (1:55–3:00)",
            "docs/antecedentes/repo_ep_v3/08_procesos/ y 10_pruebas/; video 1:55–3:00"])
fila(t, 3, ["Leandro Ochoa, Gianmarco",
            "Contrato CRM–ERP con las validaciones C1–C5 del examen parcial, que el ERP aplica a cada pedido de la tienda. En "
            "el video: el pedido del cliente en la tienda (0:50–1:55) y la evidencia 16 de 16 (4:00–4:15)",
            "docs/antecedentes/repo_ep_v3/05_arquitectura/CONTRATO_CRM_ERP.md; video 0:50–1:55 y 4:00–4:15"])
fila(t, 4, ["Urbano Lara, David Alexis",
            "Recomendación, backlog, fuentes y declaración de IA del examen parcial; correcciones de la tienda en la versión "
            "5.2 (fecha actual, ranking del mes, trazabilidad en la consulta, voz en el chat y fotos de productos). En el "
            "video: el caso del examen parcial, de la parada al cobro (3:00–4:00), y la decisión humana (4:15–4:40)",
            "docs/antecedentes/repo_ep_v3/04_backlog/, 02_fuentes/, 06_ia_etica/; producto/sie/portal/ (v5.2); video 3:00–4:00 y 4:15–4:40"])
set_par(par(46), "Se resolvió el caso de punta a punta: la parada de la llenadora se tradujo en una promesa realista que el "
                 "cliente acepta, dos entregas con prueba de entrega, dos facturas correctas y dos cobros conciliados, con 16 de 16 "
                 "resultados conformes al examen parcial y al cálculo a mano; y hoy, desde la tienda, el cliente recibe en "
                 "segundos una promesa con fechas reales que nunca supera el stock disponible. La evidencia es la bitácora de cada ejecución y la conversación de los "
                 "agentes que se consulta por pedido, no una presentación armada. Queda limitado a datos sintéticos, un CD y "
                 "sistemas simulados. Proponemos que la Gerencia de Operaciones apruebe la opción A (stock de seguridad antes de "
                 "cada parada planificada de un activo crítico) y, como mejora, que el agente de cadena de suministro reciba el "
                 "calendario de mantenimiento con dos semanas de anticipación para producir ese stock.",
        bold_prefix="Conclusiones. ")

# ------------------------------------------------------------------ 9. Guía de la carpeta
t = tabla(48)
fill_cell(t.rows[1].cells[1], "GUIA_REVISION.md · entrega/GUIA_DESPLIEGUE.md · docs/examen_final/GUIA_PORTAL.md · "
          "agentes/<agente>/FICHA.md (seis agentes y orquestador) · producto/sie/agentes/, orquestador.py, portal/ y web/ · "
          "datos/seed/ · pruebas/evidencia_final/")
fill_cell(t.rows[3].cells[1], "1) Doble clic en abrir_app.bat (o cd producto y python -m sie web). Cliente 999333444 / demo123: "
          "pedir 600 Inca Kola 500 ml y aceptar (la tienda usa la fecha de hoy; SIE_FECHA_PORTAL=examen reproduce el 07/10/2026). Interno gerencia / sie2026: Consulta de pedidos y demo del caso. "
          "2) cd producto y python -m sie caso (termina en 16 de 16 conformes). 3) reiniciar_portal.bat vuelve la tienda "
          "al estado inicial.")
fill_cell(t.rows[4].cells[1], "Python 3.11 o superior; sin dependencias para la app ni el caso. Pruebas: pip install -r "
          "requirements.txt y python -m pytest pruebas. IA opcional con su propia clave GEMINI_API_KEY en un archivo .env "
          "(sin contraseñas ni claves en la carpeta; las cuentas de prueba son ficticias).")

d.save(DOCX)
print("ok", DOCX)
