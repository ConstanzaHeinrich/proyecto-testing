# tests/conftest.py
import threading
import time
import pytest
import sys
import os
import socket

# 👉 BASE_DIR = carpeta raíz del proyecto ("challenge 9 testing")
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

# 👉 SERVER_DIR = carpeta donde está server2.py
# Si server2.py está en "testing/server2.py", dejamos así:
SERVER_DIR = os.path.join(BASE_DIR, "testing")

if SERVER_DIR not in sys.path:
    sys.path.insert(0, SERVER_DIR)

# 👇 OJO: importamos la función start_server PERO la renombramos
from server2 import start_server as server_start, HOST, PORT

#escenarios de prueba (fixtures)
@pytest.fixture(scope="session")
def start_server():
    """
    Fixture que levanta el servidor en un hilo de fondo.
    El nombre del fixture es 'start_server' (para los tests),
    pero por dentro llama a server_start (la función real).
    """
    thread = threading.Thread(target=server_start, daemon=True)
    thread.start()

    # pequeña pausa para que el server haga bind/listen
    time.sleep(0.3)

    yield
    # el hilo es daemon, se corta solo al terminar pytest


@pytest.fixture
def cliente_conectado(start_server):
    """
    Crea un cliente conectado al servidor.
    Cada test que lo use recibe un socket ya conectado.
    """
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(1)
    client.connect((HOST, PORT))
    yield client
    try:
        client.close()
    except Exception:
        pass
