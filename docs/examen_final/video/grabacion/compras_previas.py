"""Compras del día de otros clientes (antes de grabar), para que el ranking del mes no esté vacío. Sin Inca Kola 500 ml."""
from sie.portal import base, tienda
PREVIAS = [("999111222", {"PRD-002": 48, "PRD-004": 12}), ("999000001", {"PRD-003": 36, "PRD-002": 24}),
           ("999000004", {"PRD-005": 30, "PRD-006": 10}), ("999000005", {"PRD-002": 20, "PRD-004": 18}),
           ("999000006", {"PRD-007": 8, "PRD-003": 12})]
def hacer(conn):
    out = []
    for cel, carrito in PREVIAS:
        u = base.autenticar(conn, cel, "demo123")
        if not u: out.append((cel, "sin cuenta")); continue
        r = tienda.registrar_pedido(conn, u, carrito)
        if r["resultado"] == "PROPUESTA": r = tienda.decidir(conn, u, r["id_registro"], True)
        out.append((cel, r["resultado"]))
    return out
