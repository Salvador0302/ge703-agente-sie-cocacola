# Versiones de la arquitectura

| Versión | Fecha | Entrega | Qué cambió | Evidencia |
|---|---|---|---|---|
| v1.0 | 25/09/2026 | PC1 | SAP ECC/APO como backbone; Anaplan, AC Móvil/TUALI, WMS/TMS; interfaces I1–I7; hipótesis H1 | `docs/antecedentes/repo_ep_v3/01_evidencias/02_PC1_G2_Entregable_Final.pdf` |
| v2.0 · v2.1 | 11 y 16/10/2026 | PC2 | SAP Sales Cloud (CRM) y contrato I8 v1.0: EV-01 a EV-07, C1–C5, nueve códigos; I8, I9, I10 | `docs/antecedentes/repo_ep_v3/05_arquitectura/` |
| v3.0 | 23/10/2026 | EP | "Un pedido, un contrato, tres canales"; `canal_origen`; mapa O2C–P2P; contrato v1.1 | `docs/antecedentes/repo_ep_v3/` |
| **v4.0** | **07/11/2026** | **PC3** | **Agente SIE: orquestador y agente comercial sobre el contrato I8 v1.2; ERP y CRM simulados en SQLite; modos reglas y llm; bitácora; parada de mantenimiento como causa del ATP** | `arquitectura/PLAN_PC3.md`, ADR-001 a ADR-006 |
| **v5.0** | **12/12/2026** | **S15 y examen final** | **Seis agentes (mantenimiento, cadena de suministro, comercial, logística, finanzas operativas y CEO) y orquestador con continuidad O1–O5; caso integrado PED-002 de la parada al cobro, con tres variantes de excepción; informe visual HTML. La PC4 no se tomó (su nota es la de la PC3), por eso v5.0 integra lo previsto para las semanas 12 a 14** | `procesos/REGLAS_FINAL.md`, `producto/sie/caso.py`, `pruebas/evidencia_final/` |
| v5.1 | 12/12/2026 | Examen final | App web con inicio de sesión (cuentas en SQLite con PBKDF2), tienda del cliente estilo TUALI sobre una base persistente, conversación de los seis agentes por pedido (O6–O11, reglas M5, S6–S7, L1–L3, F8–F9, K6–K9) y consulta interna de todos los pedidos; caso libre con controles invariantes | `producto/sie/portal/`, `producto/sie/web/static/`, `pruebas/aceptacion/test_portal.py` |
| **v5.2** | **18/12/2026** | **Examen final** | **Correcciones del equipo a la tienda: la fecha de negocio es la fecha actual (las promesas ya no salen en octubre; `SIE_FECHA_PORTAL=examen` reproduce el 07/10/2026), reposiciones simuladas desde hoy, ranking del mes en curso, tabla de trazabilidad «qué se le consultó a cada agente» y botón «Último pedido» en la consulta, voz en el chat (dictado y lectura) y fotos de los productos** | `producto/sie/portal/`, `producto/sie/web/static/`, `pruebas/aceptacion/test_portal.py` |

## Lo que se mantiene en v4.0

- SAP ECC sigue siendo el único sistema que compromete: en el Agente SIE, solo el ERP simulado crea pedidos (ADR-003).
- Contrato I8: mismas validaciones C1–C5, mismo orden, mismos nueve códigos e idempotencia.
- Datos del EP sin cambios de valor; se cargan por fecha de corte (ADR-004).
