#!/usr/bin/env python3
import os
from datetime import datetime

FIFO1 = "/tmp/server1_fifo"
FIFO2 = "/tmp/server2_fifo"

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ensure_fifo(path):
    if not os.path.exists(path):
        os.mkfifo(path)

def process_fifo(path, server_name):
    """Читает сообщения из FIFO и пишет их в лог-файл."""
    log_file = f"log_{server_name}.txt"

    while True:
        with open(path, "r") as fifo:
            for line in fifo:
                line = line.strip()
                if not line:
                    continue
                entry = f"[{timestamp()}] {line}\n"
                print(f"[LOG] {server_name} → {line}")
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(entry)

def main():
    print("[LOG] Запуск лог-сервера через FIFO")

    ensure_fifo(FIFO1)
    ensure_fifo(FIFO2)

    pid = os.fork()
    if pid == 0:
        process_fifo(FIFO1, "server1")
    else:
        process_fifo(FIFO2, "server2")

if __name__ == "__main__":
    main()
