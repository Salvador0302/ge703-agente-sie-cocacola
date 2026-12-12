import copy
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.text.paragraph import Paragraph
from docx.table import Table

SRC = '/tmp/inf/plantilla.docx'
OUT = '/tmp/inf/GE703_EF_Informe_G2_CocaCola.docx'
d = docx.Document(SRC)
body = d.element.body


def bloques():
    out = []
    for el in body.iterchildren():
        tag = el.tag.split('}')[1]
        if tag == 'p':
            out.append(Paragraph(el, d))
        elif tag == 'tbl':
            out.append(Table(el, d))
    return out


B = bloques()
P = {i: b for i, b in enumerate(B)}


def set_par(p, texto, bold_prefix=None):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(texto)


def par_after(ref, texto, estilo=None, bold_prefix=None):
    """Inserta un párrafo nuevo después de `ref` (párrafo o tabla) y lo devuelve."""
    el = ref._element if hasattr(ref, '_element') else ref._tbl
    nuevo = copy.deepcopy(P[3]._element)  # párrafo Normal del encabezado
    el.addnext(nuevo)
    p = Paragraph(nuevo, d)
    if estilo:
        p.style = d.styles[estilo]
    set_par(p, texto, bold_prefix)
    return p


def fill_cell(cell, texto):
    partes = texto.split('\n')
    ps = cell.paragraphs
    for extra in ps[1:]:
        extra._element.getparent().remove(extra._element)
    p0 = cell.paragraphs[0]
    set_par(p0, partes[0])
    ref = p0
    for t in partes[1:]:
        nuevo = copy.deepcopy(p0._element)
        ref._element.addnext(nuevo)
        ref = Paragraph(nuevo, cell)
        set_par(ref, t)


def fill_table(t, filas, desde=1):
    """filas: lista de listas de textos; agrega filas copiando la última si faltan, borra sobrantes."""
    plantilla = t.rows[-1]._tr
    while len(t.rows) - desde < len(filas):
        t._tbl.append(copy.deepcopy(plantilla))
    while len(t.rows) - desde > len(filas):
        t._tbl.remove(t.rows[-1]._tr)
    for i, fila in enumerate(filas):
        for j, texto in enumerate(fila):
            fill_cell(t.rows[desde + i].cells[j], texto)


def fill_kv(t, valores):
    for i, v in enumerate(valores, 1):
        fill_cell(t.rows[i].cells[1], v)


def imagen_after(ref, ruta, ancho_cm, pie):
    p = par_after(ref, '')
    p.alignment = 1
    p.add_run().add_picture(ruta, width=Cm(ancho_cm))
    c = par_after(p, pie)
    c.alignment = 1
    for r in c.runs:
        r.italic = True
        r.font.size = Pt(9)
    return c


# ------------------------------------------------------------------ portada
set_par(P[1], 'Examen final: informe del caso integrado')
set_par(P[3], 'Caso «De la parada de la llenadora al cobro»: seis agentes (mantenimiento, cadena de suministro, comercial, '
              'logística, finanzas operativas y CEO) coordinados por un orquestador resuelven un mismo pedido, desde una '
              'parada de mantenimiento hasta el cobro y la decisión gerencial. Todos los datos son sintéticos.')
fill_kv(P[4], [
    'G2 · Coca-Cola Perú, a través de su embotelladora Arca Continental Lindley (ACL) · producción, distribución y venta de '
    'bebidas; canal tradicional (bodegas y mayoristas que piden por la app TUALI, por preventa o por teléfono)',
    'Barrionuevo Gutierrez, Salvador Jhou · [código]\nCornejo Palomino, José Julián · [código]\n'
    'Leandro Ochoa, Gianmarco · [código]\nUrbano Lara, David Alexis · [código]',
    'De la parada de la llenadora al cobro · pedido PED-002 de Comercial Los Olivos (CLI-002)',
    'GE703_EF_Video_G2_CocaCola.mp4 · GE703_EF_Agentes_G2_CocaCola.zip · repositorio '
    'github.com/Salvador0302/ge703-agente-sie-cocacola (rama examen-final)',
    'Agente SIE 5.1.0 · 18/12/2026 · continuidad con PC1, PC2, EP v3.0 y PC3',
])

# ------------------------------------------------------------------ 1. Problema
set_par(P[6], 'El problema que el grupo arrastra desde la PC1 es que los pedidos del canal tradicional que no entran por TUALI '
              '(teléfono y preventa) se confirman a mano, sin mirar la disponibilidad real. En el examen parcial el comité aprobó '
              '«un pedido, un contrato, tres canales»: todo pedido entra al ERP por el mismo contrato CRM–ERP (I8) con las '
              'validaciones C1–C5. Este caso muestra qué pasa después del pedido: cómo una parada de mantenimiento planificada '
              'llega hasta el cliente, la factura y la caja, y qué decisión debe tomar la gerencia para la próxima parada.')
fill_table(P[7], [
    ['Problema de negocio', 'Una parada planificada de 96 h en la línea de llenado PET 500 ml (ACT-LLN-01) deja de producir 240 '
     'paquetes de Inca Kola 500 ml y retrasa la reposición del CD Lima Norte. Sin integración, el preventista promete 600 '
     'paquetes que no hay, el cliente recibe menos sin aviso y la venta se factura y cobra tarde. Evidencia de partida: '
     'modelo del examen parcial (ATP 380 de 600 el 07/10, PED-002 con entrega parcial, FAC-002 por 380).'],
    ['Evento inicial', '03/10/2026: empieza la OT-2026-0107 (preventivo mayor de la llenadora, 03/10 06:00 a 07/10 06:00). '
     'Cuatro días después, Comercial Los Olivos pide por teléfono 600 paquetes de la promoción Fin de Año.'],
    ['Resultado esperado', 'Que el cliente reciba una promesa realista y aceptada (380 el 09/10 + 220 el 12/10), que cada '
     'entrega con prueba de entrega se facture y se cobre conciliada (S/ 13 287,74 en total) y que la gerencia reciba '
     'indicadores y alternativas para decidir. Criterio: 16 de 16 verificaciones conformes contra el modelo del examen '
     'parcial y el cálculo a mano.'],
    ['Alcance y límites', 'Incluye mantenimiento, cadena de suministro (reposición planta → CD e inventario), comercial (pedido '
     'por I8 y ATP), logística (despacho y entrega), finanzas operativas (factura, cuentas por cobrar y conciliación) y '
     'CEO. Un cliente, un producto con faltante y un CD. Producción se representa por la capacidad de la línea; el '
     'abastecimiento de insumos (P2P) no interviene. ERP, CRM y banco simulados; datos sintéticos.'],
])

# ------------------------------------------------------------------ 2. Caso del video
set_par(P[9], 'Un solo caso, de inicio a fin, identificado por el pedido PED-002. Los mismos IDs, cifras y resultados aparecen '
              'en el video, en este informe y en la carpeta de agentes (python -m sie caso).')
set_par(P[10], 'Comercial Los Olivos E.I.R.L. (CLI-002, mayorista, crédito de S/ 20 000 a 15 días, cliente «híbrido» de TUALI) '
               'tiene aceptada la cotización COT-002-V02: 600 paquetes de Inca Kola 500 ml x12 (PRD-001) a S/ 20,40 con 8 % de '
               'descuento aprobado por el supervisor. El CD Lima Norte (ALM-001) tenía prevista la reposición REP-2026-041 '
               '(240 paquetes desde la planta) para el 06/10. La OT-2026-0107 detiene 96 h la llenadora ACT-LLN-01 (60 '
               'paquetes/día asignados al CD). Corte de los datos: 03/10/2026.', bold_prefix='Descripción y datos iniciales: ')
set_par(P[11], 'el recorrido entre agentes comienza en el minuto 1:00 (paso 1, agente de mantenimiento) y termina en el 4:00 '
               '(paso 12, agente CEO); del 4:00 al 5:00 se muestran el resultado, la evidencia y la decisión humana.',
        bold_prefix='Minuto del video: ')

# ------------------------------------------------------------------ 3. Fichas de proceso
set_par(P[13], 'Una ficha por proceso, todas sobre el mismo caso. Las reglas completas, con sus valores, están en '
               'procesos/REGLAS_FINAL.md y procesos/REGLAS.md de la carpeta de agentes.')
fichas = [
    ('3.1 Mantenimiento de equipos', [
        'Mantenimiento preventivo de activos de planta. Resultado: equipos disponibles y paradas planificadas cuyo impacto en '
        'la capacidad se conoce y se avisa a tiempo.',
        'Una OT que entra en ejecución. Necesita: activo, horas de parada, criticidad, capacidad de la línea y producto '
        'principal (OT-2026-0107, ACT-LLN-01, 96 h, criticidad A, 60 paq/día, PRD-001).',
        'Planificar y ejecutar la OT (Jefe de mantenimiento de planta) → calcular la capacidad perdida → identificar '
        'reposiciones afectadas → avisar a Planeamiento CD (agente).',
        'M1 la OT debe estar planificada (una correctiva en activo crítico se escala). M2 capacidad perdida = capacidad × horas '
        '/ 24 = 240 paquetes. M3 afecta toda reposición del producto prevista entre el inicio de la OT y su fin + 5 días. '
        'M4 activo de criticidad A = aviso prioritario.',
        'Agente de mantenimiento: calcula el impacto y avisa. No mueve fechas ni cambia el plan de mantenimiento; la duración y '
        'una parada correctiva las decide el Jefe de mantenimiento.',
        'IMPACTO-CAPACIDAD: 240 paquetes perdidos y REP-2026-041 afectada → lo usa cadena de suministro (regla O1).',
        'Contraste con el modelo: 60 × 96 / 24 = 240, igual al faltante del examen parcial. Evidencia: paso 1 del video y '
        'pruebas/evidencia_final/caso_normal.txt.']),
    ('3.2 Cadena de suministro (producción y reposición al CD)', [
        'Abastecer el CD Lima Norte desde la planta para que el ATP cubra la demanda. Producción interviene como capacidad de '
        'la línea de llenado; el abastecimiento de insumos (preformas, concentrado) no cambia en este caso.',
        'Aviso de mantenimiento (OT, fin de la parada, reposición afectada); plan de reposición, inventario y pedidos del CD; '
        'después, la llegada del lote.',
        'Reprogramar la reposición → medir la cobertura del CD → alertar el riesgo de quiebre (agente) → reasignar stock o '
        'pedir transferencias (Planeamiento CD) → recibir el lote y liberar los pendientes.',
        'S1 nueva fecha = fin de la OT + 5 días de lead time (07/10 + 5 = 12/10). S2 el ATP debe cubrir (días hasta la reposición '
        '+ 3) × 45 paq/día: 462 < 540 → alerta. S3 recepción solo si la cantidad coincide. S4 informar los pedidos cubiertos.',
        'Agente de cadena de suministro: reprograma, alerta y registra la recepción. No promete al cliente ni despacha; '
        'Planeamiento CD decide reasignaciones.',
        'REP-2026-041 al 12/10 y ALERTA-COBERTURA (la usa comercial al prometer); el 12/10 RECEPCION-CONFORME libera 220 '
        'paquetes para PED-002 (los usa logística).',
        'Fecha 12/10 igual a plan_reposicion del examen parcial; ATP 380 el 07/10 recalculado por el ERP simulado. Evidencia: '
        'pasos 2 y 7.']),
    ('3.3 Comercial (pedido y promesa)', [
        'Convertir la cotización aceptada en un pedido confirmado con una promesa que se pueda cumplir (contrato CRM–ERP I8).',
        'Llamada del cliente registrada en el CRM (07/10, 600 paquetes); cotización aceptada; consulta de ATP.',
        'Identificar la cotización y enviar la solicitud (agente) → validar C1–C5 y proponer la promesa (ERP) → confirmar con el '
        'cliente (Preventista 2) → reenviar con la aceptación (agente) → crear el pedido (solo el ERP).',
        'R2 solo una cotización aceptada y vigente genera solicitud. C1 cliente activo, C2 crédito (13 287,74 ≤ 20 000), C3 precio '
        'vigente, C4 descuento aprobado, C5 ATP: 380 de 600 → ATP-PARCIAL. R6 el parcial exige la aceptación del cliente.',
        'Agente comercial: interpreta el pedido (con IA opcional), envía EV-02/EV-05 y escala. No crea pedidos, no aprueba '
        'descuentos ni acepta promesas: el Preventista 2 confirma con el cliente.',
        'PED-002 por S/ 13 287,74 con dos tramos (380 el 09/10 y 220 el 12/10) → el orquestador programa logística (regla O2).',
        'PED-002 coincide al céntimo con el examen parcial; esperado ATP-PARCIAL y OK-PROMESA-ALT. Evidencia: pasos 3 y 4.']),
    ('3.4 Logística (despacho y entrega)', [
        'Entregar cada tramo completo, en la ventana del cliente y con prueba de entrega (POD) que permita facturar.',
        'Tramos del pedido (cantidad y fecha), stock del CD, dirección y ventana de entrega, capacidad del camión y la firma del '
        'cliente.',
        'Verificar stock, ventana y carga, despachar y registrar la entrega (agente) → firmar la guía (cliente) → regularizar '
        'una entrega sin POD (Supervisor de distribución).',
        'L1 stock físico ≥ tramo (380 ≥ 380; 240 ≥ 220). L2 descarga dentro de la ventana Lun-Vie 07:00-12:00 (llega 07:20). '
        'L3 ≤ 400 paquetes por camión. L4 «Confirmada» solo con POD y receptor; sin POD se escala. L5 registra entrega y salida.',
        'Agente de logística: despacha y registra. No cambia cantidades ni decide si se factura.',
        'ENT-002 (09/10, 380, POD-002) y ENT-002-2 (12/10, 220, POD-002-2) → finanzas (regla O3).',
        'ENT-002 coincide con entregas del examen parcial; 380 + 220 = 600. Evidencia: pasos 5 y 8.']),
    ('3.5 Finanzas operativas (efecto financiero)', [
        'Convertir cada entrega en una factura correcta, controlar el crédito del cliente y aplicar los cobros con conciliación.',
        'Entrega con POD; precio y descuento del pedido; días y límite de crédito del cliente; abonos del banco con referencia.',
        'Verificar la entrega, emitir la factura y controlar la exposición (agente) → recibir el abono y conciliarlo (agente) → '
        'resolver bloqueos y partidas no conciliadas (Facturación y Tesorería).',
        'F1 facturar solo con POD. F2 importe = cantidad × 20,40 × 0,92 + IGV 18 %. F3 lo facturado no supera el pedido. F4 '
        'vence a 15 días. F5 exposición ≤ 80 % del límite (66 %). F6 el abono se aplica solo si su referencia y su importe '
        'coinciden con la factura. F7 pedido cobrado → CEO.',
        'Agente de finanzas operativas: emite facturas simuladas y aplica abonos conciliados. No anula facturas ni aplica '
        'abonos dudosos.',
        'FAC-002 S/ 8 415,57 (vence 24/10) y FAC-002-2 S/ 4 872,17 (vence 27/10); abonos del 24/10 y 27/10 conciliados; pedido '
        'cerrado → CEO (regla O4).',
        'FAC-002 y su vencimiento coinciden con facturas del examen parcial; FAC-002-2 = 13 287,74 − 8 415,57. Evidencia: pasos '
        '6, 9, 10 y 11.']),
]
plantilla_ficha = P[14]
ultimo = P[13]
tablas = []
for i, (titulo, valores) in enumerate(fichas):
    h = par_after(ultimo, titulo, estilo='Heading 2' if 'Heading 2' in [s.name for s in d.styles] else None)
    if i == 0:
        t = plantilla_ficha
        h._element.addnext(t._tbl)
    else:
        nueva = copy.deepcopy(plantilla_ficha._tbl)
        h._element.addnext(nueva)
        t = Table(nueva, d)
    fill_kv(t, [f'{titulo.split(" ", 1)[1]}. {valores[0]}'] + valores[1:])
    ultimo = t
P[15]._element.getparent().remove(P[15]._element)

# ------------------------------------------------------------------ 4. Agentes y orquestador
set_par(P[17], 'Seis agentes, uno por proceso, más el orquestador. En todos, las reglas del negocio deciden y quedan en la '
               'bitácora; la IA generativa (Gemini o Claude, opcional) solo interpreta el pedido en texto libre y redacta las '
               'explicaciones, y se descarta si escribe una cifra que no está en los hechos. Fichas en agentes/<agente>/FICHA.md.')
fill_table(P[18], [
    ['Mantenimiento', 'Traduce la OT en capacidad perdida y reposiciones afectadas', 'Recibe: OT-2026-0107. Entrega: 240 paq '
     'perdidos, aviso a cadena', 'mantenimiento.py · paso 1'],
    ['Cadena de suministro', 'Reprograma la reposición, mide la cobertura y recibe lotes', 'Recibe: aviso y lote. Entrega: REP al '
     '12/10, alerta, recepción', 'cadena_suministro.py · pasos 2 y 7'],
    ['Comercial (con el ERP)', 'Lleva el pedido por el contrato I8; el ERP valida C1–C5 y el ATP', 'Recibe: llamada y decisión del '
     'preventista. Entrega: ATP-PARCIAL, PED-002', 'agentes/comercial/ · pasos 3 y 4'],
    ['Logística', 'Despacha cada tramo con stock, ventana, camión y POD', 'Recibe: tramos. Entrega: ENT-002 y ENT-002-2',
     'logistica.py · pasos 5 y 8'],
    ['Finanzas operativas', 'Factura por entrega, controla crédito y concilia abonos', 'Recibe: entregas y abonos. Entrega: '
     'FAC-002, FAC-002-2, pagos aplicados', 'finanzas_operativas.py · pasos 6, 9, 10, 11'],
    ['CEO', 'Consolida indicadores y causa raíz; recomienda a la gerencia', 'Recibe: pedido cobrado. Entrega: K1–K5 y opciones A, '
     'B y C', 'ceo.py · paso 12 · informe HTML'],
])
set_par(P[19], 'Lo activan los eventos externos del caso (inicio de la OT, la llamada del cliente, la llegada del lote, los '
               'abonos) y las decisiones de las personas. Decide a qué agente llamar solo por el tipo de evento (por ejemplo, '
               '«entrega» → logística) y no interpreta el negocio. Conserva el identificador del caso (run), la cola de eventos '
               'ordenada por fecha de negocio y cada paso en la bitácora. Enlaza los resultados con cinco reglas de continuidad: '
               'O1 mantenimiento → cadena, O2 pedido creado → un despacho por tramo, O3 entrega → finanzas, O4 pedido cobrado → '
               'CEO y O5 pausa hasta que decide una persona. Coordina dos decisiones humanas del caso: la aceptación del cliente '
               '(Preventista 2, 08/10) y la política para paradas (Gerencia de Operaciones). Cualquier evento que un agente '
               'proponga fuera de esa tabla se rechaza y queda registrado.', bold_prefix='Orquestador. ')
imagen_after(P[19], '/tmp/inf/flujo.png', 16, 'Figura 1. Recorrido de los seis agentes y el orquestador (informe visual que genera '
             'python -m sie caso; pruebas/evidencia_final/caso_PED-002_normal.html).')

# ------------------------------------------------------------------ 5. Recorrido
set_par(P[21], 'Cada fila es un paso de la misma ejecución (run registrado en la bitácora). El dato que sale de un paso es la '
               'entrada del siguiente.')
fill_table(P[22], [
    ['1', '03/10 · Mantenimiento · OT-2026-0107', 'M2: 60 × 96 / 24 = 240 paq; M3 afecta REP-2026-041. Orquestador: evento '
     'externo', 'IMPACTO-CAPACIDAD → cadena (O1)'],
    ['2', '03/10 · Cadena · REP-2026-041', 'S1: 07/10 + 5 = 12/10; S2: ATP 462 < 540', 'Reposición al 12/10 y alerta a '
     'Planeamiento CD'],
    ['3', '07/10 · Comercial + ERP · llamada de Los Olivos, 600 paq', 'C1–C4 ✔; C5 ✖ ATP 380 de 600; causa OT-2026-0107',
     'ATP-PARCIAL: 380 el 09/10 + 220 el 12/10; escala a Preventista 2 (O5)'],
    ['4', '08/10 · Comercial + ERP · decisión del Preventista 2', 'El cliente acepta (ACEP-SOL-002-2); EV-05; C5b',
     'PED-002 S/ 13 287,74; dos despachos programados (O2)'],
    ['5', '09/10 · Logística · tramo 1', 'L1 380 ≥ 380, L2 llega 07:20, L3 ≤ 400, L4 POD-002', 'ENT-002 → finanzas (O3)'],
    ['6', '09/10 · Finanzas · ENT-002', 'F1 con POD; F2 S/ 8 415,57; F4 vence 24/10; F5 66 %', 'FAC-002 emitida'],
    ['7', '12/10 · Cadena · llegada del lote', 'S3 240 de 240; S4 cubre los 220 de PED-002', 'Stock liberado para el tramo 2'],
    ['8', '12/10 · Logística · tramo 2', 'L1 240 ≥ 220; L4 POD-002-2', 'ENT-002-2 → finanzas (O3)'],
    ['9', '12/10 · Finanzas · ENT-002-2', 'F2 S/ 4 872,17; F3 100 % del pedido', 'FAC-002-2 emitida'],
    ['10', '24/10 · Finanzas · abono del banco', 'F6 referencia SIM-F001-000002 = FAC-002, importe exacto', 'Cobro aplicado'],
    ['11', '27/10 · Finanzas · abono del banco', 'F6 conciliado con FAC-002-2; F7 pedido cobrado', 'PED-002 cerrado → CEO (O4)'],
    ['12', '27/10 · CEO · indicadores', 'K1–K5: 380 de 600 a tiempo, S/ 4 872,17 diferidos 3 días, alternativas A/B/C',
     'Recomienda A; espera a la Gerencia (O5)'],
])
set_par(P[23], 'La coherencia se mantiene porque todos los agentes trabajan sobre la misma base (ERP y CRM simulados) y el mismo '
               'identificador del caso: cada documento referencia al anterior (PED-002 → ENT-002 → FAC-002 → PAG-002-1). La '
               'bitácora guarda, por cada paso, la regla evaluada (✔/✖), los IDs, las cifras, a quién se escaló y la fecha de '
               'negocio; se consulta con python -m sie bitacora --run <run> y se resume en el informe visual HTML.')

# ------------------------------------------------------------------ 6. Resultados
fill_table(P[25], [
    ['ATP-PARCIAL el 07/10 (ATP 380 de 600)', 'ATP-PARCIAL · ATP 380 · causa OT-2026-0107', 'Paso 3 · caso_normal.txt · '
     'video 1:30', 'La promesa telefónica ya no se hace a ciegas: el cliente sabe que recibe 380 y cuándo llega el resto'],
    ['PED-002 por S/ 13 287,74 (examen parcial)', '13287.74', 'Paso 4 · tabla final · video 1:45', 'El pedido se crea solo con '
     'una promesa aceptada'],
    ['ENT-002: 380 · FAC-002: S/ 8 415,57, vence 24/10', '380 · 8415.57 · 2026-10-24', 'Pasos 5 y 6 · video 2:00', 'Se '
     'factura lo entregado con POD: la cuenta por cobrar nace con evidencia'],
    ['FAC-002-2: S/ 4 872,17 (13 287,74 − 8 415,57)', '4872.17', 'Paso 9 · video 3:00', 'Venta completa, pero 3 días después '
     'de lo prometido'],
    ['Pedido cobrado y cerrado', 'Dos abonos conciliados; S/ 13 287,74', 'Pasos 10 y 11 · video 3:15', 'Caja aplicada sin '
     'partidas abiertas'],
    ['Indicadores y recomendación del CEO', '380 de 600 a tiempo (63 %), OTIF no; S/ 4 872,17 diferidos; recomienda A',
     'Paso 12 · informe HTML · video 3:45 y 4:00', 'La causa raíz es la parada; la decisión es de política, no del pedido'],
])
set_par(P[26], 'Aprobar la política para paradas planificadas de activos críticos. Opción A (recomendada por el agente CEO): '
               'producir antes 240 paquetes de stock de seguridad en cada parada de un activo A; costo de mantener ≈ S/ 16,69 '
               'por parada (240 × S/ 14,10 × 20 % anual × 9 días / 365). Opción B: mantener la política y aceptar entregas '
               'parciales. Opción C: mover las paradas a semanas de menor demanda.', bold_prefix='Decisión que debe tomar una persona: ')
set_par(P[27], 'la Gerencia de Operaciones en el Comité S&OP. Usa los indicadores K1–K5 del agente CEO (nivel de servicio, '
               'venta diferida, cobranza, causa raíz y costo de las alternativas). Criterio: el costo de proteger la capacidad '
               '(S/ 16,69) frente al margen en riesgo por parada (240 × (18,77 − 14,10) = S/ 1 120,32) y la venta en riesgo '
               '(S/ 5 315,10 con IGV), siempre que la línea tenga holgura antes de la parada. Consecuencias: con A, '
               'mantenimiento coordina su calendario con Planeamiento, producción adelanta lotes y el CD guarda 9 días más '
               'de inventario; con B se repiten las entregas parciales; con C mantenimiento asume el riesgo técnico de '
               'postergar.', bold_prefix='Responsable, información y criterio: ')
set_par(P[28], 'El caso une los cuatro frentes. Mantenimiento → capacidad: 96 h quitan 240 paquetes. Capacidad → inventario: el '
               'CD queda con ATP 380 y llega a 0 físico el 09/10 hasta la reposición. Inventario → cumplimiento: 63 % a tiempo '
               'y OTIF perdido. Cumplimiento → finanzas: S/ 4 872,17 se facturan y cobran 3 días después (costo financiero '
               '≈ S/ 4,81 al 12 % anual), con la exposición de crédito del cliente en 66 %. Como en el caso Alicorp de la '
               'S14, vender no es lo mismo que cobrar: la caja depende de entregar con evidencia.')
imagen_after(P[28], '/tmp/inf/kpis.png', 16, 'Figura 2. Indicadores del agente CEO para PED-002 (informe visual del caso).')

# ------------------------------------------------------------------ 7. Fuentes
fill_table(P[30], [
    ['Modelo de datos del examen parcial (datos/seed, 24 tablas) · 10/2026', 'Sintético (elaborado por el grupo)', 'Clientes, '
     'cotizaciones, precios, pedidos, entregas, facturas e inventario del caso', 'Valores didácticos, no de ACL; validado: '
     'PED-002, ENT-002 y FAC-002 coinciden al céntimo con lo que crean los agentes'],
    ['OT-2026-0107, activos y plan de reposición (PC3)', 'Sintético', 'Capacidad perdida, reposición y causa del faltante',
     'Supuesto: 60 paq/día de la línea asignados al CD; validado a mano (240 paquetes)'],
    ['Supuestos de operación (producto/sie/supuestos.py)', 'Sintético (supuesto del equipo)', 'Lead time 5 días, cobertura 3 '
     'días × 45 paq/día, camión de 400 paquetes, umbral de crédito 80 %, costo de capital 12 %, costo de inventario 20 %',
     'No medidos; se declaran como supuestos y se pueden cambiar en un solo archivo'],
    ['Guion del caso (producto/sie/caso.py)', 'Simulado', 'Llamada del cliente, firma de los POD, llegada del lote, abonos del '
     'banco y decisiones de las personas', 'Representa hechos externos; no hay conexión con TUALI, SAP ni bancos'],
    ['Materiales del curso GE703 (semanas 9 a 14) y referencias públicas de ACL y Coca-Cola (fuentes/BIBLIOGRAFIA.md)',
     'Público y del curso', 'Procesos, conceptos de ATP, OTIF, conciliación y S&OP; contexto de la empresa',
     'Fecha de acceso en la bibliografía; no aportan cifras al caso'],
])
set_par(P[31], 'Ejecución real: las reglas de los seis agentes, el orquestador, los cálculos, la base SQLite y la bitácora de cada '
               'corrida (16 de 16 verificaciones conformes y 103 pruebas automáticas). Simulación: ERP SAP ECC y CRM sobre '
               'SQLite, banco, transportista y decisiones humanas. Resultados esperados: tomados del examen parcial y calculados a '
               'mano. Uso de IA: el código y la redacción se elaboraron con asistencia de IA generativa (Claude), revisada por el '
               'equipo, y el agente puede usar Gemini o Claude en modo llm solo para interpretar y redactar '
               '(fuentes/DECLARACION_IA.md). Limitaciones: un cliente, un producto y un CD; sin costos reales de ACL; las '
               'alternativas del CEO son órdenes de magnitud para decidir, no un presupuesto. No se requirió una demostración '
               'separada de excepciones, pero la carpeta incluye tres variantes del mismo caso (entrega sin POD, abono sin '
               'referencia y rechazo del cliente).')

# ------------------------------------------------------------------ 8. Contribuciones
fill_table(P[33], [
    ['Barrionuevo Gutierrez, Salvador Jhou (líder)', 'Arquitectura de los seis agentes y el orquestador, reglas M/S/L/F/K/O, '
     'implementación, pruebas, informe visual y consolidación del informe y el video', 'producto/sie/, procesos/REGLAS_FINAL.md, '
     'commits de la rama examen-final'],
    ['Cornejo Palomino, José Julián', '[Completar: p. ej., validación del recorrido O2C y de los procesos de logística y '
     'mantenimiento del caso; revisión de las fichas 3.1 y 3.4]', '[Archivo o sección]'],
    ['Leandro Ochoa, Gianmarco', '[Completar: p. ej., cálculo a mano de los resultados esperados (ATP, importes, vencimientos) '
     'y revisión de las reglas F1–F7]', '[Archivo o sección]'],
    ['Urbano Lara, David Alexis', '[Completar: p. ej., fuentes, supuestos y limitaciones (sección 7) y revisión de la decisión '
     'gerencial]', '[Archivo o sección]'],
])
set_par(P[34], 'Se resolvió el caso de punta a punta: la parada de la llenadora se tradujo en una promesa realista que el '
               'cliente aceptó, dos entregas con prueba de entrega, dos facturas correctas y dos cobros conciliados, con 16 '
               'de 16 resultados conformes al examen parcial y al cálculo a mano. La evidencia es la bitácora de una sola '
               'ejecución, no una presentación armada. Queda limitado a datos sintéticos, un producto y sistemas simulados. '
               'Proponemos que la Gerencia de Operaciones apruebe la opción A (stock de seguridad antes de cada parada '
               'planificada de un activo crítico) y, como mejora, que el agente de cadena de suministro reciba el calendario '
               'de mantenimiento con dos semanas de anticipación para producir ese stock.', bold_prefix='Conclusiones. ')

# ------------------------------------------------------------------ 9. Guía de la carpeta
fill_kv(P[36], [
    'GUIA_REVISION.md (esta guía, ampliada) · agentes/<agente>/FICHA.md (seis agentes y orquestador) · '
    'producto/sie/agentes/ y producto/sie/orquestador.py · datos/seed/ · pruebas/evidencia_final/ · video '
    'GE703_EF_Video_G2_CocaCola.mp4',
    'Datos: datos/seed/ (sintéticos, corte 03/10/2026). Eventos y decisiones del caso: producto/sie/caso.py. En el video se '
    'usa la variante normal; evidencia: pruebas/evidencia_final/caso_normal.txt y caso_PED-002_normal.html.',
    '1) Abrir caso_PED-002_normal.html. 2) En una terminal: cd producto y python -m sie caso (termina en 16 de 16 '
    'conformes). 3) python -m sie caso --pausa para seguir paso a paso. 4) Comparar la tabla final con datos/seed/.',
    'Python 3.11 o superior; sin dependencias para el caso. Pruebas: pip install -r requirements.txt y python -m pytest '
    'pruebas. Modo llm opcional con su propia clave en .env (sin contraseñas en la carpeta).',
    'Se ejecuta: reglas, orquestador, cálculos y bitácora. Simulado: ERP, CRM, banco, transportista y decisiones humanas. '
    'No incluido: acceso a sistemas reales de ACL.',
])

d.save(OUT)
print('ok', OUT)
