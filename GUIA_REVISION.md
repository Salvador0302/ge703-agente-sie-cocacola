# Guía breve para revisar la carpeta de agentes · GE703 · G2 · Coca-Cola / ACL · Examen final

**Caso integrado:** «De la parada de la llenadora al cobro» · pedido **PED-002** de Comercial Los Olivos (CLI-002) · 600 paquetes de Inca Kola 500 ml (PRD-001) · S/ 13 287,74. Mismo caso en el video (`GE703_EF_Video_G2_CocaCola.mp4`), el informe (`GE703_EF_Informe_G2_CocaCola.pdf`) y esta carpeta.

## 1. Índice de archivos

| Qué busca | Dónde está |
|---|---|
| Los seis agentes | `producto/sie/agentes/`: `mantenimiento.py`, `cadena_suministro.py`, `comercial/`, `logistica.py`, `finanzas_operativas.py`, `ceo.py` · fichas en `agentes/<agente>/FICHA.md` |
| El orquestador | `producto/sie/orquestador.py` (rutas y reglas de continuidad O1–O5) · ficha en `agentes/orquestador/FICHA.md` |
| El caso y sus datos de entrada | `producto/sie/caso.py` (eventos externos y decisiones humanas simuladas) · `datos/seed/` (24 tablas sintéticas) |
| Reglas del negocio | `procesos/REGLAS_FINAL.md` (M, S, L, F, K, O) y `procesos/REGLAS.md` (comercial y ERP: C1–C5) |
| Supuestos numéricos | `producto/sie/supuestos.py` |
| Evidencia de la ejecución | `pruebas/evidencia_final/`: salida de consola de cada variante (`caso_*.txt`), informe visual (`caso_PED-002_*.html`), capturas, diagnóstico y pruebas automáticas |
| Guía de instalación y fallos | `entrega/GUIA_DESPLIEGUE.md` |

## 2. Caso y datos de prueba usados en el video

| Dato | Valor | Origen |
|---|---|---|
| Orden de trabajo | OT-2026-0107 · 96 h · llenadora ACT-LLN-01 (60 paq/día) | `datos/seed/ordenes_trabajo.csv`, `activos.csv` |
| Reposición afectada | REP-2026-041 · 240 paquetes · prevista 06/10 | `datos/seed/plan_reposicion.csv` |
| Pedido del cliente | 07/10 · teléfono · 600 paquetes · cotización COT-002-V02 (8 % aprobado) | `cotizaciones_cab.csv`, guion del caso |
| Decisión del preventista | 08/10 · acepta 380 + 220 · evidencia ACEP-SOL-002-2 | guion del caso (simulada) |
| Entregas | ENT-002 (09/10, 380, POD-002) y ENT-002-2 (12/10, 220, POD-002-2) | creadas por el agente de logística; ENT-002 coincide con `entregas_cab.csv` del EP |
| Facturas | FAC-002 S/ 8 415,57 (vence 24/10) y FAC-002-2 S/ 4 872,17 (vence 27/10) | creadas por el agente de finanzas; FAC-002 coincide al céntimo con `facturas_cab.csv` del EP |
| Abonos | PAG-002-1 (24/10) y PAG-002-2 (27/10) con referencia | guion del caso (simulados) |

## 3. Cómo revisar el caso (5 minutos)

1. Abra `pruebas/evidencia_final/caso_PED-002_normal.html` en el navegador (no requiere internet): indicadores, diagrama, cada paso con sus reglas ✔/✖ y la decisión gerencial.
2. Para ejecutarlo usted mismo: en una terminal, `cd producto` y `python -m sie caso` (Python 3.11+, sin instalar nada). Termina con «16 de 16 verificaciones conformes» y escribe el mismo informe en `salidas/`.
3. Para ver el recorrido con pausas: `python -m sie caso --pausa`. Para un solo agente: `--agente finanzas_operativas`.
4. Para contrastar con el examen parcial: la tabla final compara PED-002, ENT-002 y FAC-002 con `datos/seed/` (modelo del EP) y FAC-002-2 con el cálculo a mano (13 287,74 − 8 415,57).
5. Excepciones del mismo caso: `--variante sin-pod`, `--variante abono-sin-referencia`, `--variante rechaza`.
6. Bitácora completa del run: `python -m sie bitacora --run <run>` (el run aparece al final).

## 4. Requisitos y acceso

- Python 3.11 o superior en Windows, macOS o Linux. Sin dependencias para el caso; `pip install -r requirements.txt` solo para las pruebas automáticas y la interfaz Streamlit opcional.
- Sin contraseñas ni API keys en la carpeta. El modo `llm` (Gemini gratis o Claude) es opcional: copie `.env.example` como `.env` y ponga su propia clave (`entrega/GUIA_DESPLIEGUE.md`). Sin clave, todo corre en modo `reglas` con el mismo resultado.

## 5. Límites de la revisión

| Se ejecuta de verdad | Está simulado | Requiere acceso autorizado (no incluido) |
|---|---|---|
| Las reglas de los seis agentes, el orquestador, los cálculos, la base SQLite y la bitácora | El ERP SAP ECC y el CRM (SQLite), la llamada del cliente, la firma del POD, la llegada del lote, los abonos del banco y las decisiones de las personas | Sistemas reales de ACL (SAP, TUALI, banco). Todos los datos son sintéticos y no representan cifras de ACL |
