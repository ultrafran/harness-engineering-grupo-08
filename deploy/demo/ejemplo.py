"""Cargar los ocho casos ficticios en una instancia local vacía."""
import json
from urllib.request import Request, urlopen


def api(path="", data=None, method=None):
    request = Request(
        "http://127.0.0.1:8018/tickets" + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
        method=method,
    )
    with urlopen(request, timeout=5) as response:
        return json.load(response)


def cargar():
    if api():
        raise SystemExit("La bandeja ya tiene tickets. No se agregaron ejemplos.")
    clientes = ["Faro Digital", "Andes Sur", "Grupo Litoral", "Nexo Labs"]
    casos = [
        ("Accesos", "Restablecer contraseña del portal", "media", "Equipo A", 1, True),
        ("Software", "Actualizar el cliente de correo", "baja", "", 1, False),
        ("Redes", "Intermitencia en la red de planta", "alta", "Equipo B", 3, False),
        ("Equipos", "Configurar estación de trabajo", "media", "Equipo C", 1, True),
        ("Accesos", "Alta de usuario para ventas", "baja", "", 1, False),
        ("Facturación", "Error al exportar informe mensual", "media", "Equipo A", 1, False),
        ("Redes", "No conecta la VPN de la sucursal", "alta", "Equipo B", 2, False),
        ("Infraestructura", "Servidor de producción sin acceso", "urgente", "", 1, False),
    ]
    for i, (categoria, descripcion, prioridad, agente, nivel, cerrar) in enumerate(casos):
        ticket = api(data={
            "cliente": clientes[i % len(clientes)],
            "nombre": "Usuario Demo",
            "contacto": "demo@example.test",
            "categoria": categoria,
            "descripcion": descripcion,
            "prioridad": prioridad,
        })
        ruta = "/" + ticket["id"]
        if agente:
            api(ruta + "/asignacion", {"responsable": agente}, "PUT")
            api(ruta + "/respuestas", {"texto": "Recibimos el pedido y estamos revisando el caso."})
        for _ in range(1, nivel):
            api(ruta + "/escalar", {})
        if cerrar:
            api(ruta + "/cerrar", {})


if __name__ == "__main__":
    cargar()
