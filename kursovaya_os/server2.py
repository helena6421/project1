#!/usr/bin/env python3
import socket
import threading
import os

import psutil

LOG_SERVER = ("127.0.0.1", 6000)


def log_send(message: str) -> None:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.sendto(f"SERVER2:{message}".encode("utf-8"), LOG_SERVER)
    except Exception:
        pass
    finally:
        try:
            sock.close()
        except Exception:
            pass


def get_pid() -> int:
    return os.getpid()


def get_thread_count() -> int:
    p = psutil.Process()
    return p.num_threads()


def handle_client(conn: socket.socket, addr) -> None:
    print(f"[SERVER2] Клиент подключился: {addr}")
    log_send(f"CONNECT {addr}")
    try:
        with conn:
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                line = data.decode("utf-8").strip()
                if not line:
                    continue

                log_send(f"CMD {addr} -> {line}")

                if line == "GET_PID":
                    ans = str(get_pid())
                elif line == "GET_THREAD_COUNT":
                    ans = str(get_thread_count())
                else:
                    ans = "ERR UNKNOWN_COMMAND"

                conn.sendall((ans + "\n").encode("utf-8"))
                log_send(f"ANS {addr} -> {ans}")
    finally:
        print(f"[SERVER2] Клиент отключился: {addr}")
        log_send(f"DISCONNECT {addr}")


def run_server(host: str = "127.0.0.1", port: int = 5002) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((host, port))
    sock.listen()
    print(f"[SERVER2] Запущен на {host}:{port}, ожидание подключений...")

    try:
        while True:
            conn, addr = sock.accept()
            th = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            th.start()
    except KeyboardInterrupt:
        print("\n[SERVER2] Остановка сервера...")
    finally:
        sock.close()


if __name__ == "__main__":
    run_server()
