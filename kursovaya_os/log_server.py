#!/usr/bin/env python3
import socket
from datetime import datetime


HOST = "127.0.0.1"
PORT = 6000  # UDP-порт сервера логирования


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_to_file(server_name: str, text: str) -> None:
    """
    Запись строки в лог-файл для указанного сервера.
    server_name ожидается "SERVER1" или "SERVER2".
    """
    filename = f"log_{server_name}.txt"
    line = f"[{timestamp()}] {text}\n"
    with open(filename, "a", encoding="utf-8") as f:
        f.write(line)


def run_log_server() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    print(f"[LOG] Сервер логирования запущен на {HOST}:{PORT}")

    try:
        while True:
            data, addr = sock.recvfrom(4096)
            msg = data.decode("utf-8").strip()
            if not msg or ":" not in msg:
                continue

            # Формат: SERVER1:ТЕКСТ или SERVER2:ТЕКСТ
            server_name, text = msg.split(":", 1)
            log_to_file(server_name, text)
            print(f"[LOG] {server_name}: {text}")
    except KeyboardInterrupt:
        print("\n[LOG] Остановка сервера логирования...")
    finally:
        sock.close()


if __name__ == "__main__":
    run_log_server()
