# tests/integration/test_integracion.py
import socket
import time
import pytest

from server2 import HOST, PORT


def _crear_cliente():
    """
    Crea un cliente conectado al servidor, lee (si llega) el mensaje de bienvenida
    y devuelve el socket listo para usar.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)  # evitamos que se cuelgue eternamente
    s.connect((HOST, PORT))

    # Intentamos leer el mensaje de bienvenida (si el server lo manda)
    try:
        _ = s.recv(1024)
    except socket.timeout:
        # Si no llega nada, no es grave para las pruebas
        pass

    return s


def test_conexion_basica(start_server):
    """
    1️⃣ Conexión básica:
    - El servidor levanta (via fixture start_server).
    - Un cliente se conecta sin errores.
    - Recibe un mensaje de bienvenida o al menos no se corta.
    """
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(1)

    client.connect((HOST, PORT))

    data = client.recv(1024)
    texto = data.decode("utf-8", errors="ignore").lower()

    # No nos ponemos súper estrictos, solo verificamos que algo llegó
    # y opcionalmente que contenga 'bienvenido'
    assert "bienvenido" in texto

    client.close()


def test_broadcast_entre_clientes(start_server):
    """
    2️⃣ Broadcast entre clientes:
    - Conectamos dos clientes A y B.
    - A envía "hola".
    - B recibe "hola".
    - A no se recibe a sí mismo (no eco).
    """
    a = _crear_cliente()
    b = _crear_cliente()

    mensaje = "hola"
    a.send(mensaje.encode("utf-8"))

    # B debería recibir el mensaje
    data_b = b.recv(1024)
    texto_b = data_b.decode("utf-8", errors="ignore")
    assert mensaje in texto_b

    # A NO debería recibir su propio mensaje (no eco)
    a.settimeout(0.3)
    with pytest.raises(socket.timeout):
        _ = a.recv(1024)

    a.close()
    b.close()


def test_desconexion_inesperada(start_server):
    """
    3️⃣ Desconexión inesperada:
    - Tres clientes A, B y C conectados.
    - A se desconecta "feo" (close directo).
    - B envía "sigo aca".
    - C recibe el mensaje sin que el servidor se caiga.
    """
    a = _crear_cliente()
    b = _crear_cliente()
    c = _crear_cliente()

    # A se desconecta sin avisar
    a.close()

    # Le damos un toque de tiempo al server para que procese la desconexión
    time.sleep(0.1)

    mensaje = "sigo aca"
    b.send(mensaje.encode("utf-8"))

    data_c = c.recv(1024)
    texto_c = data_c.decode("utf-8", errors="ignore")

    assert mensaje in texto_c

    b.close()
    c.close()
