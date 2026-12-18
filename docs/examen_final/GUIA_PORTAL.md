# Guía rápida: tienda del cliente y consulta de pedidos (app web)

**Abrir:** doble clic en `abrir_app.bat` → se abre http://127.0.0.1:8765 con el inicio de sesión. Si ya estaba abierta, cierre la ventana negra anterior antes (si no, verá la versión vieja) y recargue con Ctrl + F5.

## 1 · Como cliente (2 minutos)

| Hacer | Decir |
|---|---|
| Elegir **Comercial Los Olivos** (999333444 / demo123) → Ingresar | «El cliente entra a su tienda: precio de su lista mayorista, 5 % de descuento y lo disponible hoy en el CD.» |
| En Inca Kola 500 ml poner **600** → Revisar mi pedido → Confirmar | «Aún no se envió nada. Al confirmar, el CRM arma la cotización y el pedido entra al orquestador.» |
| Mostrar la animación de los seis agentes | «Comercial lo valida con el ERP; mantenimiento revisa paradas; cadena, de dónde sale cada paquete; logística, camión y hora; finanzas, crédito y facturas; el CEO responde.» |
| Leer la propuesta (con la fecha de hoy; el 18/12/2026 sale 380 el lunes 21/12 y 220 el miércoles 23/12) | «Hoy hay 380 en el CD; el saldo llega con la próxima reposición, a 5 días, que tiene cupo libre. La tienda trabaja con la fecha actual; con `SIE_FECHA_PORTAL=examen` reproduce el 07/10/2026 del examen parcial, donde la causa es la parada de la llenadora (380 el 09/10 y 220 el 12/10).» |
| **Aceptar estas fechas** | «La decisión es del cliente (O5). Al aceptar, el ERP crea el pedido con dos entregas (EV-05) y el CEO confirma.» |

En la tienda también se ve: las **imágenes referenciales** de cada producto (ilustraciones propias, sin logos de marca), la etiqueta de **estado de ventas** (🔥 más vendido, ⭐ top ventas, venta regular, 📉 menos vendido) con su barra de popularidad, el **ranking de ventas** de los últimos 30 días (se mueve con cada pedido: «↗ 24 hoy») y los filtros «Más vendidos / Menos vendidos / Menor precio / Más disponibles».

**Asistente de compras (💬, abajo a la derecha):** pregúntele «¿Qué es lo más vendido?», «¿Hay stock de Inca Kola 500 ml?», «¿Cuándo llegaría mi pedido?» o pídale «Quiero 24 paquetes de Coca-Cola 500 ml»: propone el producto y el cliente lo agrega al carrito con un clic. Con la API key responde la IA (Gemini) solo con los datos de ese cliente y cada cifra se verifica; si la IA inventa un número o falla, responde el asistente de reglas. Decir: «La IA conversa, pero no decide: no confirma pedidos, ni fechas, ni descuentos; eso lo hacen las reglas y los seis agentes».

Otros clientes para probar: **Bodega Don Lucho** (999111222) con pocos paquetes → «Te llegará el jueves 08/10/2026»; **Comercial Andahuaylas** (999000011) → no aceptado por crédito; **Bodega El Paraíso** (999000012) → alta pendiente; otra vez Inca Kola después de los 600 → ya no hay cupo en la reposición (S7).

## 2 · Como equipo interno (2 minutos)

| Hacer | Decir |
|---|---|
| Salir → «Equipo interno» → **gerencia / sie2026** | «El equipo entra a la demo del caso integrado y a la consulta.» |
| **📋 Consulta de pedidos** | «Todos los pedidos, del más reciente al más antiguo: los de la tienda y los históricos del modelo.» |
| Elegir el pedido de Los Olivos | «Arriba, la respuesta exacta que recibió el cliente. Abajo, la conversación: cada agente pasa el expediente al siguiente con una regla del orquestador (O6 a O10).» |
| Clic en **Cadena de suministro** (o la fila 3 de la tabla de trazabilidad) | «S6: 402 − 22 = 380 disponibles para 600. S7: faltan 220 y la próxima reposición trae 240 con cupo libre: el saldo tiene respaldo.» |
| Clic en **CEO** | «K7 y K8: solo ofrece la propuesta si las cinco áreas están conformes y cubre todo lo pedido. Luego O11: la aceptación vuelve al CEO.» |
| Clic en **PED-…** (Pedido ERP) | «Y este es el pedido que creó el ERP en la base: no es una tabla impresa.» |

## Cuentas

Clientes: `999111222` Don Lucho, `999333444` Los Olivos, `9990000NN` para CLI-0NN (001, 004 a 012). Clave `demo123`. Internos: `gerencia`, `analista`, clave `sie2026`. Todo es ficticio; las claves se guardan con PBKDF2-SHA256 y sal en `datos/portal_sie.sqlite3`.

## Fotos propias de los productos

Si el equipo tiene fotos propias, se copian en `producto/sie/web/static/productos/` con el código del producto como nombre (`PRD-001.jpg`, `PRD-002.png`, …) y la tienda las usa en lugar de la ilustración.

## Reiniciar

Los pedidos quedan guardados y reducen la disponibilidad de los siguientes. Para volver a empezar (por ejemplo, antes de exponer): cerrar la app y doble clic en `reiniciar_portal.bat` (deja un respaldo de la base anterior).
