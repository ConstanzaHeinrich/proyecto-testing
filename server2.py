import socket
import threading  # para manejar múltiples clientes en paralelo

HOST = "127.0.0.1"  # dirección del servidor
PORT = 1234         # puerto del servidor


def validar_mensaje(texto: str) -> bool:
    """
    Valida que el mensaje no esté vacío ni sea solo espacios
    y que no supere los 200 caracteres.
    """
    texto_limpio = texto.strip()
    return bool(texto_limpio) and len(texto_limpio) <= 200


def broadcast(message, sender_socket, clients, lock):
    """
    Envía un mensaje a todos los clientes conectados excepto al emisor.
    Maneja errores de envío y elimina clientes caídos.
    """
    with lock:  # Solo un hilo modifica la lista a la vez
        for client in clients.copy():  # recorremos una copia por si hay que borrar
            if client is sender_socket:
                continue
            try:
                client.send(message)
            except Exception as e:
                print(f"[ERROR] Error al enviar mensaje a cliente: {e}")
                # Si falla el envío, cerramos y sacamos al cliente
                try:
                    client.close()
                except Exception:
                    pass
                if client in clients:
                    clients.remove(client)


def handle_client(client_socket, clients, lock):
    """
    Maneja la comunicación con un cliente específico.
    Recibe mensajes en bucle y los reenvía con broadcast.
    Si el cliente se desconecta, limpia recursos.
    """
    try:
        while True:
            message = client_socket.recv(1024)
            # Si message viene vacío, el cliente cerró la conexión
            if not message:
                raise ConnectionError("desconectado")

            # Decodificamos para validar
            texto = message.decode("utf-8", errors="ignore")

            # ⛔ No reenviamos mensajes inválidos
            if not validar_mensaje(texto):
                # opcional: avisar al cliente
                try:
                    client_socket.send("mensaje inválido\n".encode("utf-8"))
                except Exception:
                    pass
                # seguimos el loop sin hacer broadcast
                continue

            print(f"mensaje recibido: {texto}")

            # Reenviamos el mensaje original (en bytes) a los demás
            broadcast(message, client_socket, clients, lock)
    except Exception as e:
        print(f"Error en hilo de cliente: {e}")
    finally:
        # Limpiamos el cliente de la lista y cerramos el socket
        with lock:
            if client_socket in clients:
                clients.remove(client_socket)
        try:
            client_socket.close()
        except Exception:
            pass
        print("[INFO] Cliente desconectado y limpiado")


def receive_connections(server_socket, clients, lock):
    """
    Acepta nuevas conexiones en bucle, las agrega a la lista de clientes
    y levanta un hilo handle_client por cada una.
    """
    while True:
        try:
            client_socket, address = server_socket.accept()
            print(f"[INFO] Cliente conectado desde {address}")
            with lock:
                clients.append(client_socket)

            # Mensaje de bienvenida opcional
            try:
                client_socket.send("bienvenido al chat!\n".encode("utf-8"))
            except Exception as e:
                print(f"[ERROR] No se pudo enviar mensaje de bienvenida: {e}")

            # Hilo por cliente
            thread = threading.Thread(
                target=handle_client,
                args=(client_socket, clients, lock),
                daemon=True,
            )
            thread.start()
        except Exception as e:
            print(f"[ERROR] Error al aceptar conexiones: {e}")


def start_server():
    """
    Crea el socket del servidor, hace bind y listen,
    inicializa la lista de clientes y el lock,
    y delega en receive_connections.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Permite reusar el puerto si reiniciás el server rápido
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    print(f"servidor activo de {HOST}: {PORT}")

    clients = []
    lock = threading.Lock()

    receive_connections(server_socket, clients, lock)


if __name__ == "__main__":
    start_server()
