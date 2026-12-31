"""Privacidad también a través del servidor HTTP real y su configuración de logs."""
import json
import os
import socket
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def test_r13_logs_servidor_real(database_url, datos, tmp_path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    logfile = tmp_path / "uvicorn.log"
    base = f"http://127.0.0.1:{port}"
    with logfile.open("w") as stream:
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1",
            "--port", str(port), "--no-access-log", "--log-config", "app/logging.json",
        ], env={**os.environ, "DATABASE_URL": database_url}, stdout=stream, stderr=stream)
        try:
            deadline = time.monotonic() + 15
            while True:
                try:
                    with urlopen(base + "/openapi.json", timeout=1) as response:
                        assert response.status == 200
                    break
                except (URLError, TimeoutError):
                    if process.poll() is not None or time.monotonic() >= deadline:
                        raise AssertionError(logfile.read_text()) from None
                    time.sleep(0.1)
            datos.update(nombre="MARCADOR_NOMBRE_RUNTIME", contacto="MARCADOR_CONTACTO_RUNTIME")
            request = Request(base + "/tickets", data=json.dumps(datos).encode(), headers={"Content-Type": "application/json"})
            with urlopen(request, timeout=5) as response:
                assert response.status == 201
                ticket = json.load(response)
            # MDA-2: probar escrituras reales del servidor con marcadores sensibles en texto.
            for suffix, method, payload, expected in (
                ("asignacion", "PUT", {"persona_id": "persona-009"}, 200),
                ("respuestas", "POST", {"autor_id": "persona-010", "texto": datos["nombre"] + " " + datos["contacto"]}, 201),
            ):
                write = Request(base + "/tickets/" + ticket["id"] + "/" + suffix,
                                method=method, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
                with urlopen(write, timeout=5) as response:
                    assert response.status == expected
            for path in ("/tickets/" + ticket["id"], "/tickets?cliente=MARCADOR_NOMBRE_RUNTIME"):
                with urlopen(base + path, timeout=5) as response:
                    assert response.status == 200
            request = Request(base + "/tickets", data=json.dumps({**datos, "prioridad": "invalida"}).encode(), headers={"Content-Type": "application/json"})
            try:
                urlopen(request, timeout=5)
            except HTTPError as error:
                assert error.code == 422
            else:
                raise AssertionError("Se aceptó prioridad inválida")
        finally:
            process.terminate()
            process.wait(timeout=10)
    logs = logfile.read_text()
    assert "request_completed" in logs
    assert "MARCADOR_NOMBRE_RUNTIME" not in logs
    assert "MARCADOR_CONTACTO_RUNTIME" not in logs
