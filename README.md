# Agente SIE · Coca-Cola / ACL · GE703 G2 · Examen final

Seis agentes de IA, uno por proceso, coordinados por un orquestador, resuelven un caso de punta a punta: **una parada de mantenimiento en la llenadora termina en una promesa parcial al cliente, dos entregas, dos facturas, dos cobros y una decisión gerencial.**

| | |
|---|---|
| Curso | GE703 Sistemas Integrados Empresariales · UNI / FIIS · 2026-2 |
| Grupo | G2 |
| Empresa | Coca-Cola, a través de Arca Continental Lindley (ACL), Perú · canal tradicional (bodegas y mayoristas que piden por TUALI, preventa o teléfono) |
| Integrantes | Barrionuevo Gutierrez, Salvador Jhou (líder y arquitecto) · Cornejo Palomino, José Julián · Leandro Ochoa, Gianmarco · Urbano Lara, David Alexis |
| Versión | Agente SIE 5.1.0 · examen final (entrega 18/12/2026, examen 19/12/2026) · S15: demo del agente de finanzas operativas (12/12/2026) |

## El caso: «De la parada de la llenadora al cobro» (PED-002)

```mermaid
sequenceDiagram
    autonumber
    participant MT as Mantenimiento
    participant CS as Cadena de suministro
    participant CO as Comercial + ERP
    participant P as Preventista 2
    participant LG as Logística
    participant FI as Finanzas operativas
    participant CEO as Agente CEO
    participant G as Gerencia (S&OP)
    Note over MT: 03/10 · OT-2026-0107 · 96 h en la llenadora ACT-LLN-01
    MT->>CS: O1 · −240 paquetes de PRD-001 · afecta REP-2026-041
    CS->>CS: S1 reposición del 06/10 al 12/10 · S2 alerta: ATP 462 < 540
    Note over CO: 07/10 · Los Olivos pide 600 paquetes por teléfono
    CO->>CO: C1–C4 ✔ · C5 ✖ ATP 380 de 600 → ATP-PARCIAL (causa OT-2026-0107)
    CO->>P: O5 · escala: ¿el cliente acepta 380 el 09/10 + 220 el 12/10?
    P-->>CO: 08/10 · acepta (ACEP-SOL-002-2) → EV-05 → el ERP crea PED-002 · S/ 13 287,74
    CO->>LG: O2 · un despacho por tramo
    LG->>FI: 09/10 · ENT-002 · 380 con POD-002 (O3)
    FI->>FI: FAC-002 · S/ 8 415,57 · vence 24/10 · exposición 66 %
    CS->>LG: 12/10 · llegan 240 paquetes (REP-2026-041)
    LG->>FI: 12/10 · ENT-002-2 · 220 con POD-002-2 (O3)
    FI->>FI: FAC-002-2 · S/ 4 872,17 · 24/10 y 27/10 abonos conciliados
    FI->>CEO: O4 · pedido cobrado completo
    CEO->>G: O5 · 380 de 600 a tiempo · S/ 4 872,17 diferidos 3 días · recomienda A: pre-producir 240 paquetes (≈ S/ 16,69)
```

Todo el recorrido sale de **una sola ejecución** y queda en la bitácora. Resultado verificado: **16 de 16** contra el modelo del examen parcial y el cálculo a mano (`pruebas/evidencia_final/`).

## App web: login, tienda del cliente y consulta de pedidos

Doble clic en `abrir_app.bat` (o `python -m sie web` en `producto/`) abre http://127.0.0.1:8765 con una pantalla de **inicio de sesión**. Las cuentas están en la base del portal (`datos/portal_sie.sqlite3`, tabla `usuarios`, clave con PBKDF2-SHA256 y sal; datos ficticios):

| Cuenta | Usuario | Clave | Entra a |
|---|---|---|---|
| Cliente · Bodega Don Lucho (contado) | `999111222` | `demo123` | Tienda |
| Cliente · Comercial Los Olivos (mayorista, crédito 15 días) | `999333444` | `demo123` | Tienda |
| Cliente · Comercial Andahuaylas (crédito bloqueado) / Bodega El Paraíso (alta pendiente) | `999000011` / `999000012` | `demo123` | Tienda |
| Otros clientes | `9990000NN` (NN = número de CLI) | `demo123` | Tienda |
| Equipo interno | `gerencia` o `analista` | `sie2026` | Demo de los agentes y **Consulta de pedidos** |

- **Cliente:** ve el catálogo con imágenes referenciales, su precio (segmento, 5 % de descuento, IGV), la disponibilidad del CD y el estado de ventas de cada producto (más vendido, top, regular, menos vendido, con el ranking de 30 días); conversa con el **asistente de compras** (IA verificada o reglas), arma el carrito y confirma. Los seis agentes revisan el pedido (O6–O10) y el CEO le responde: «Te llegará el jueves 08/10/2026», una **propuesta en dos entregas** que puede aceptar o rechazar, o el motivo por el que no se acepta. «Mis pedidos» guarda su historial.
- **Equipo interno:** entra a la demo del caso integrado y a **Consulta de pedidos**: todos los pedidos (los de la tienda y los históricos del modelo), del más reciente al más antiguo. Al elegir uno se ve la respuesta que recibió el cliente, la conversación de los seis agentes y, al hacer clic en cada agente, todas sus reglas ✔/✖, la interpretación de la IA, los escalamientos y los IDs en el ERP.
- La base del portal persiste: los pedidos confirmados reducen la disponibilidad de los siguientes. `reiniciar_portal.bat` (o `python -m sie portal --reiniciar`) la respalda y la deja como nueva. Reglas: [`procesos/REGLAS_FINAL.md`](procesos/REGLAS_FINAL.md#pedido-desde-la-tienda-del-cliente-portal--o6o11).

## Cómo verlo en 1 minuto

Requisito: Python 3.11 o superior. **No hay que instalar nada.**

```powershell
cd producto
python -m sie caso                                   # caso integrado, seis agentes, y genera el informe visual HTML
python -m sie caso --pausa                           # paso a paso (Enter), para exponer
python -m sie caso --agente finanzas_operativas      # solo un agente
python -m sie caso --variante sin-pod                # excepción: entrega sin prueba de entrega → factura bloqueada
python -m sie caso --variante abono-sin-referencia   # excepción: abono que no se puede conciliar → Tesorería
python -m sie caso --variante rechaza                # excepción: el cliente rechaza la promesa → no hay pedido
python -m sie caso --decision-ceo A                  # registra la decisión gerencial (simulada)
python -m sie bitacora --run <run>                   # bitácora completa del caso
python -m sie demo normal                            # demos de la PC3: solo el agente comercial (Don Lucho, TUALI)
python -m sie demo excepcion                         # demos de la PC3: Los Olivos, ATP 380 de 600
python -m sie agentes                                # los seis agentes y sus eventos
python -m sie diagnostico                            # verifica el entorno
```

Cada ejecución termina con la tabla **esperado frente a observado** y escribe `salidas/caso_PED-002_<variante>.html`: indicadores, diagrama del recorrido, cada regla ✔/✖ desde la bitácora y la decisión gerencial (botón ▶ o teclas ← → para presentar). Guía completa: [`entrega/GUIA_DESPLIEGUE.md`](entrega/GUIA_DESPLIEGUE.md).

## Los agentes

| # | Agente | Qué resuelve | Reglas | Decide una persona |
|---|---|---|---|---|
| 1 | [Mantenimiento](agentes/mantenimiento/FICHA.md) | OT → capacidad perdida → reposiciones afectadas | M1–M4 | Jefe de mantenimiento (OT correctiva) |
| 2 | [Cadena de suministro](agentes/cadena_suministro/FICHA.md) | Reprogramar la reposición, vigilar la cobertura, recibir lotes | S1–S4 | Planeamiento CD |
| 3 | [Comercial](agentes/comercial/FICHA.md) | Pedido por el contrato I8; el ERP valida C1–C5 y el ATP | R2, R6–R9 · C1–C5 | Preventista (promesa alternativa) |
| 4 | [Logística](agentes/logistica/FICHA.md) | Despacho por tramo: stock, ventana, camión y POD | L1–L5 | Supervisor de distribución |
| 5 | [Finanzas operativas](agentes/finanzas_operativas/FICHA.md) | Factura por entrega, exposición de crédito y conciliación | F1–F7 | Facturación, Tesorería |
| 6 | [CEO](agentes/ceo/FICHA.md) | Indicadores, causa raíz y alternativas para la gerencia | K1–K5 | Gerencia de Operaciones (Comité S&OP) |
| — | [Orquestador](agentes/orquestador/FICHA.md) | Enruta por tipo de evento y aplica la continuidad | O1–O5 | Pausa el caso hasta que la persona decide |

Reglas completas y valores del caso: [`procesos/REGLAS_FINAL.md`](procesos/REGLAS_FINAL.md) (nuevas) y [`procesos/REGLAS.md`](procesos/REGLAS.md) (comercial y ERP, desde la PC3).

## Principios de diseño

- **Las reglas deciden; la IA interpreta y redacta.** Cada decisión sale de una regla con ID y queda en la bitácora. En modo `llm` (Gemini gratis o Claude), la IA interpreta el pedido en texto libre con herramientas de solo lectura y redacta las explicaciones; si escribe una cifra que no está en los hechos, se descarta (ADR-001).
- **Cada agente hace solo lo de su proceso.** Solo el ERP crea pedidos (ADR-003); logística no decide si se factura; finanzas vuelve a verificar el POD; el CEO solo lee y recomienda.
- **El orquestador no decide el negocio.** Enruta por tipo de evento y solo despacha lo que permite la tabla de continuidad O1–O5; cualquier otro intento queda registrado como rechazado.
- **Toda excepción tiene dueño.** Escalamiento con objeto, causa, opciones, responsable y fecha límite (ADR-005).
- **Se ejecuta sin dependencias.** Python 3.11 y SQLite; pytest, Streamlit y las API de IA son opcionales (ADR-002).

## Datos, simulación y límites

| Tipo | Qué incluye |
|---|---|
| **Real** | La ejecución de las reglas, los cálculos y la bitácora de cada corrida |
| **Sintético** | Todo `datos/seed/` (modelo del examen parcial): clientes «(sintético)», precios, pedidos, entregas, facturas, la OT-2026-0107, el plan de reposición y la capacidad de la línea. Supuestos numéricos en `producto/sie/supuestos.py` |
| **Simulado** | El ERP (SAP ECC) y el CRM sobre SQLite; la llamada del cliente, la firma del POD, la llegada del lote, los abonos del banco y las decisiones de las personas (guion en `producto/sie/caso.py`) |

Sin datos personales ni contraseñas. La API key de Gemini va en un `.env` local que no se versiona ni entra en el ZIP.

## Estado

| Componente | Evidencia |
|---|---|
| Seis agentes y orquestador con continuidad | `producto/sie/agentes/`, `producto/sie/orquestador.py` |
| Caso integrado y cuatro variantes | `producto/sie/caso.py` · `pruebas/evidencia_final/caso_*.txt` y `.html` |
| Informe visual autocontenido | `producto/sie/reporte.py` · `pruebas/evidencia_final/captura_caso_*.png` |
| 103 pruebas automáticas | `pruebas/` · `pruebas/evidencia_final/pytest.txt` (`python -m pytest pruebas`) |
| Demo de la S15 | [`docs/s15/GUION_S15.md`](docs/s15/GUION_S15.md) |
| Antecedentes (EP, PC3) | `docs/antecedentes/`, `docs/entregables_pc3/` |

## Estructura

| Carpeta | Contenido |
|---|---|
| `agentes/` | Ficha de cada agente y del orquestador |
| `procesos/` | Reglas (`REGLAS_FINAL.md`, `REGLAS.md`), eventos, controles y la cadena parada → ATP → promesa |
| `producto/` | Código del paquete `sie`: agentes, orquestador, caso integrado, ERP y CRM simulados, CLI, informe HTML e interfaz |
| `datos/` | Datos de prueba (`seed/`), diccionario, fuentes y tratamiento de datos sensibles |
| `pruebas/` | Pruebas automáticas, evidencia de la PC3 (`evidencia/`) y del examen final (`evidencia_final/`) |
| `arquitectura/` | Vistas, interfaces, decisiones (ADR) y contrato I8 |
| `entrega/` | Guía de despliegue y script del ZIP |
| `fuentes/` | Bibliografía, licencias y declaración de uso de IA |
| `docs/` | Antecedentes del curso y entregables anteriores |

## Licencia

Código bajo licencia MIT (`LICENSE`). El material del curso en `docs/antecedentes/` pertenece a la UNI FIIS (GE703) y se incluye solo para revisión académica. Uso de IA declarado en [`fuentes/DECLARACION_IA.md`](fuentes/DECLARACION_IA.md).
