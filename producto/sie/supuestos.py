"""Supuestos del equipo para los agentes del examen final (datos sintéticos, escala didáctica).

Cada constante es un supuesto declarado, no un dato real de Arca Continental Lindley. Se usan en las reglas
de los agentes de mantenimiento, cadena de suministro, logística, finanzas operativas y CEO, y se citan en el
informe final (sección 7, "Fuentes, datos y límites").
"""

from __future__ import annotations

from datetime import date, time, timedelta

#: Días entre el fin de una parada de la línea y la llegada al CD del lote que se dejó de producir:
#: producción del lote, liberación de calidad y traslado planta → CD Lima Norte (SUPUESTO).
LEAD_TIME_REPOSICION = timedelta(days=5)

#: Capacidad del camión de reparto de la ruta R-03 (ACT-CAM-01), en paquetes x12 de 500 ml (SUPUESTO).
CAPACIDAD_CAMION_PAQ = 400

#: Hora de salida del CD y duración estimada hasta Los Olivos (SUPUESTO didáctico, no medido).
HORA_SALIDA_CD = time(6, 30)
TRANSITO_RUTA_R03 = timedelta(minutes=50)
SERVICIO_DESCARGA = timedelta(minutes=40)

#: Días de cobertura mínima del CD para el producto (política de inventario, SUPUESTO).
COBERTURA_MINIMA_DIAS = 3

#: Demanda promedio diaria de PRD-001 en el CD Lima Norte, en paquetes (SUPUESTO, escala del modelo del EP).
DEMANDA_DIARIA_PRD001 = 45

#: Umbral de alerta de exposición de crédito: saldo por cobrar / límite (SUPUESTO de Créditos y Cobranzas).
UMBRAL_EXPOSICION_CREDITO = 0.80

#: Tolerancia de conciliación bancaria (soles).
TOLERANCIA_CONCILIACION = 0.01

#: Tasa de costo de capital anual para valorizar el costo del dinero en el tiempo (SUPUESTO, referencia didáctica).
COSTO_CAPITAL_ANUAL = 0.12

#: Costo de mantener inventario anual, como porcentaje del costo del producto (SUPUESTO).
COSTO_MANTENER_INVENTARIO_ANUAL = 0.20

#: Plazo para que el responsable humano resuelva un escalamiento de los nuevos agentes (SUPUESTO, ADR-005).
PLAZO_ESCALAMIENTO = timedelta(days=1)

#: Camiones disponibles por día para la ruta del cliente: un despacho de más de 400 paquetes sale en varios viajes
#: el mismo día, hasta este número de camiones (SUPUESTO de transporte).
FLOTA_CAMIONES_DIA = 3

#: Portal del cliente (tienda): fecha de negocio simulada. Se fija en el día del caso del examen parcial para que la
#: disponibilidad, la parada y la reposición sean las del modelo (SUPUESTO de la demostración).
FECHA_PORTAL = date(2026, 10, 7)

#: Reposición didáctica por SKU que no tiene un ingreso planificado en el seed: 240 paquetes a los 5 días de la fecha
#: del portal, para poder prometer un saldo en dos entregas (SUPUESTO, no es un plan APO real).
REPOSICION_SIMULADA_PAQ = 240
DIAS_REPOSICION_SIMULADA = 5

#: Descuento estándar del portal sobre el precio sin IGV, dentro del máximo sin aprobación de la lista (SUPUESTO).
DESCUENTO_PORTAL = 0.05
