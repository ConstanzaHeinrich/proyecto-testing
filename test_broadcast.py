import threading
from server2 import broadcast


class FakeClient: # mock, simulación de un componente externo de un software para poder hacer pruebas
    """
    Cliente falso que simula un socket con .send()
    para guardar los mensajes recibidos.
    """

    def __init__(self, nombre=""):
        self.nombre = nombre
        self.recibidos = []
        self.romper = False  # si True, simula error en send

    def send(self, message: bytes):
        if self.romper:
            raise Exception("Fallo en send() simulado")
        self.recibidos.append(message)

    def close(self):
        # no hace nada, solo para imitar socket real
        pass


def test_broadcast_envia_a_todos_menos_al_emisor(): #caso positivo
    lock = threading.Lock()

    c1 = FakeClient("c1")
    c2 = FakeClient("c2")
    c3 = FakeClient("c3")

    clients = [c1, c2, c3]
    mensaje = b"hola a todos"

    broadcast(mensaje, c1, clients, lock)

    # c2 y c3 reciben el mensaje
    assert c2.recibidos == [mensaje]
    assert c3.recibidos == [mensaje]

    # c1 (emisor) no recibe nada
    assert c1.recibidos == []


def test_broadcast_elimina_cliente_que_rompe(): #caso negativo
    lock = threading.Lock()

    ok_client = FakeClient("ok")
    bad_client = FakeClient("bad")
    bad_client.romper = True  # este va a tirar excepción en send

    clients = [ok_client, bad_client]
    mensaje = b"mensaje de prueba"

    # No debería lanzar excepción
    broadcast(mensaje, ok_client, clients, lock)

    # bad_client debe haber sido eliminado de la lista
    assert bad_client not in clients

    # ok_client sigue en la lista
    assert ok_client in clients

    # Como el emisor NO recibe su propio mensaje, esperamos lista vacía
    assert ok_client.recibidos == []
