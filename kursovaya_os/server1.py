import socket
import threading

LOG_SERVER_HOST = "127.0.0.1"
LOG_SERVER_PORT = 6000

# Здесь сервер хранит реальные размеры монитора клиента
client_screen_width = None
client_screen_height = None

def log_send(msg):
    """Отправка сообщения на log_server.py"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((LOG_SERVER_HOST, LOG_SERVER_PORT))
            s.sendall(msg.encode("utf-8"))
    except:
        pass

def handle_client(conn, addr):
    global client_screen_width, client_screen_height

    log_send(f"SERVER1: Клиент подключился: {addr}")

    while True:
        data = conn.recv(1024)
        if not data:
            break

        cmd = data.decode().strip()
        log_send(f"SERVER1:CMD {cmd}")

        # -------------------------------------------------------
        # Клиент передаёт реальные размеры своего монитора
        # -------------------------------------------------------
        if cmd.startswith("CLIENT_SCREEN_SIZE"):
            try:
                _, values = cmd.split(" ")
                w, h = values.split(":")
                client_screen_width = int(w)
                client_screen_height = int(h)

                log_send(f"SERVER1: размер экрана → {w}x{h}")
                conn.sendall(b"OK")

            except:
                conn.sendall(b"ERR")

        # -------------------------------------------------------
        # Сервер возвращает ширину/высоту основного монитора
        # -------------------------------------------------------
        elif cmd == "GET_SCREEN_SIZE":
            if client_screen_width is None:
                conn.sendall(b"NO_DATA")
            else:
                response = f"{client_screen_width}:{client_screen_height}"
                conn.sendall(response.encode("utf-8"))

        # -------------------------------------------------------
        # Возвращаем цвет пикселя (модель)
        # -------------------------------------------------------
        elif cmd.startswith("GET_PIXEL_COLOR"):
            try:
                _, coords = cmd.split(":")
                x = int(coords.split(":")[0])
                y = int(coords.split(":")[1])

                r = (x * 37 + y * 17) % 256
                g = (x * 11 + y * 53) % 256
                b = (x * 29 + y * 7) % 256

                conn.sendall(f"{r}:{g}:{b}".encode("utf-8"))

            except:
                conn.sendall(b"ERR")

        else:
            conn.sendall(b"UNKNOWN")

    conn.close()
    log_send(f"SERVER1: Клиент отключился: {addr}")

def start_server():
    HOST = "127.0.0.1"
    PORT = 5001

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()

        log_send("SERVER1: START")

        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()
