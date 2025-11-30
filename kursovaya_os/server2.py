#!/usr/bin/env python3
import socket
import threading
import os
from datetime import datetime
import psutil

FIFO2 = "/tmp/server2_fifo"


def log_write(text):
    """Пишет строку в FIFO (канал) → log_server."""
    try:
        with open(FIFO2, "w") as fifo:
            fifo.write(text + "\n")
    except:
        pass


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_pid():
    return os.getpid()


def get_thread_count():
    p = psutil.Process()
    return p.num_threads()


def handle_client(conn, addr):
    log_write(f"CONNECT {addr}")
    print(f"[SERVER2] Клиент подключился: {addr}")

    try:
        with conn:
            while True:
                data = conn.recv(4096)
                if not data:
                    break

                cmd = data.decode().strip()
                log_write(f"CMD {addr} → {cmd}")

                if cmd == "GET_PID":
                    ans = f"TIME {now()} VALUE {get_pid()}"

                elif cmd == "GET_THREAD_COUNT":
                    ans = f"TIME {now()} VALUE {get_thread_count()}"

                else:
                    ans = f"TIME {now()} ERR UNKNOWN_COMMAND"

                conn.sendall((ans + "\n").encode())
                log_write(f"ANS {addr} → {ans}")

    finally:
        log_write(f"DISCONNECT {addr}")
        print(f"[SERVER2] Клиент отключился: {addr}")


def run():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 5002))
    sock.listen()

    print("[SERVER2] Запущен (FIFO логирование)…")
    log_write("START")

    while True:
        conn, addr = sock.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    run()
