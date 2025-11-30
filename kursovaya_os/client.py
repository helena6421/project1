#!/usr/bin/env python3
import socket
import threading
import time
import sys

SERVER1_HOST = "127.0.0.1"
SERVER1_PORT = 5001

SERVER2_HOST = "127.0.0.1"
SERVER2_PORT = 5002

AUTOUPDATE_INTERVAL = 2


# =============================================================
#                   ОБОБЩЁННОЕ ПОДКЛЮЧЕНИЕ
# =============================================================

class ServerConnection:
    def __init__(self, name, host, port):
        self.name = name
        self.host = host
        self.port = port
        self.sock = None
        self.connected = False

    def connect(self):
        if self.connected:
            print(f"[{self.name}] Уже подключено.")
            return True
        
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.connected = True
            print(f"[{self.name}] Подключение успешно.")
            return True
        except Exception as e:
            print(f"[{self.name}] Ошибка подключения: {e}")
            return False

    def disconnect(self):
        if not self.connected:
            print(f"[{self.name}] Уже отключено.")
            return
        
        try:
            self.sock.close()
        except:
            pass
        
        self.connected = False
        print(f"[{self.name}] Отключено.")

    def send_command(self, cmd):
        if not self.connected:
            print(f"[{self.name}] Не подключен.")
            return None

        try:
            self.sock.sendall((cmd + "\n").encode())
            reply = self.sock.recv(4096).decode().strip()
            return reply
        except Exception as e:
            print(f"[{self.name}] Ошибка взаимодействия: {e}")
            self.connected = False
            return None


# =============================================================
#                   АВТООБНОВЛЕНИЕ
# =============================================================

class AutoUpdater(threading.Thread):
    def __init__(self, client):
        super().__init__(daemon=True)
        self.client = client
        self.running = False

    def run(self):
        while self.running:
            self.client.update_all()
            time.sleep(AUTOUPDATE_INTERVAL)


# =============================================================
#                        ЛОГИКА КЛИЕНТА
# =============================================================

class ClientApp:
    def __init__(self):
        self.server1 = ServerConnection("SERVER1", SERVER1_HOST, SERVER1_PORT)
        self.server2 = ServerConnection("SERVER2", SERVER2_HOST, SERVER2_PORT)
        self.updater = None

    def update_from_server1(self):
        print("\n===== SERVER1 =====")
        print("Размер экрана:", self.server1.send_command("GET_SCREEN_SIZE"))
        print("Пиксель [100,100]:", self.server1.send_command("GET_PIXEL_COLOR:100:100"))

    def update_from_server2(self):
        print("\n===== SERVER2 =====")
        print("PID:", self.server2.send_command("GET_PID"))
        print("Количество потоков:", self.server2.send_command("GET_THREAD_COUNT"))

    def update_all(self):
        if self.server1.connected:
            self.update_from_server1()
        if self.server2.connected:
            self.update_from_server2()

    def enable_autoupdate(self):
        if self.updater and self.updater.running:
            print("[AUTO] Уже включено.")
            return
        
        self.updater = AutoUpdater(self)
        self.updater.running = True
        self.updater.start()
        print("[AUTO] Автообновление включено.")

    def disable_autoupdate(self):
        if self.updater:
            self.updater.running = False
            print("[AUTO] Автообновление выключено.")

    def menu(self):
        while True:
            print("\n=========== КЛИЕНТСКОЕ ПРИЛОЖЕНИЕ ===========")
            print("1 — Подключиться к SERVER1")
            print("2 — Подключиться к SERVER2")
            print("3 — Отключиться от SERVER1")
            print("4 — Отключиться от SERVER2")
            print("5 — Получить данные со всех подключенных серверов")
            print("6 — Включить автообновление")
            print("7 — Выключить автообновление")
            print("0 — ВЫХОД")
            print("==============================================")

            cmd = input("Ваш выбор: ").strip()

            if cmd == "1":
                self.server1.connect()
            elif cmd == "2":
                self.server2.connect()
            elif cmd == "3":
                self.server1.disconnect()
            elif cmd == "4":
                self.server2.disconnect()
            elif cmd == "5":
                self.update_all()
            elif cmd == "6":
                self.enable_autoupdate()
            elif cmd == "7":
                self.disable_autoupdate()
            elif cmd == "0":
                self.disable_autoupdate()
                self.server1.disconnect()
                self.server2.disconnect()
                print("Выход.")
                break
            else:
                print("Неизвестная команда.")


if __name__ == "__main__":
    try:
        app = ClientApp()
        app.menu()
    except KeyboardInterrupt:
        print("\nВыход по Ctrl+C")
        sys.exit(0)
