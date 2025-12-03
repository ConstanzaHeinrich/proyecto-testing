import socket
import threading

HOST = "127.0.0.1"  # Igual al del servidor
PORT = 1234         # Igual al del servidor


def recibir_mensajes(client):
    """
    Hilo receptor: escucha mensajes del servidor y los muestra.
    """
    while True:
        try:
            mensaje = client.recv(1024)
            if not mensaje:
                print("⚠️ Conexión cerrada por el servidor.")
                break
            print(mensaje.decode("utf-8"))
        except Exception as e:
            print(f"⚠️ Error al recibir mensaje: {e}")
            break
    client.close()


def enviar_mensajes(client):
    """
    Hilo emisor: lee desde input() y envía al servidor.
    Permite salir escribiendo 'salir'.
    """
    try:
        while True:
            mensaje = input("")
            if mensaje.lower() == "salir":
                print("🚪 Cerrando conexión...")
                break
            client.send(mensaje.encode("utf-8"))
    except Exception as e:
        print(f"⚠️ Error al enviar mensaje: {e}")
    finally:
        client.close()


def main():
    # Crear socket del cliente
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
    except Exception as e:
        print(f"Error al conectar con el servidor: {e}")
        return

    # Lanzar los hilos
    thread_receptor = threading.Thread(target=recibir_mensajes, args=(client,))
    thread_receptor.start()

    thread_emisor = threading.Thread(target=enviar_mensajes, args=(client,))
    thread_emisor.start()


if __name__ == "__main__":
    main()
