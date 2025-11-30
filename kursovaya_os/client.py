#!/usr/bin/env python3
import socket
import threading
import time
import sys

SERVER1_HOST = "127.0.0.1"
SERVER2_HOST = "127.0.0.1"

SERVER1_PORT = 5001
SERVER2_PORT = 5002

AUTOUPDATE_INTERVAL = 2  # секунды между автообновлением

# =====================================================
#         Класс подключения к серверу
# =====================================================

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
            self.sock.sendall(b"EXIT\n")
        except:
            pass
        try:
            self.sock.close()
        except:
            pass
        self.connected = False
        print(f"[{self.name}] Отключено.")

    def send_command(self, cmd: str):
        if not self.connected:
            print(f"[{self.name}] Сервер не подключен.")
            return None
        try:
            self.sock.sendall((cmd + "\n").encode())
            reply = self.sock.recv(1024).decode().strip()
            return reply
        except Exception as e:
            print(f"[{self.name}] Ошибка взаимодействия: {e}")
            self.connected = False
            return None

# =====================================================
#        Поток автообновления
# =====================================================

class AutoUpdater(threading.Thread):
    def __init__(self, client):
        super().__init__(daemon=True)
        self.client = client
        self.running = False

    def run(self):
        while self.running:
            self.client.update_all()
            time.sleep(AUTOUPDATE_INTERVAL)

# =====================================================
#              КЛИЕНТСКОЕ ПРИЛОЖЕНИЕ
# =====================================================

class ClientApp:
    def __init__(self):
        self.server1 = ServerConnection("SERVER1", SERVER1_HOST, SERVER1_PORT)
        self.server2 = ServerConnection("SERVER2", SERVER2_HOST, SERVER2_PORT)
        self.updater = None  # поток создаётся динамически

    # ---------- Обновления от серверов ----------

    def update_from_server1(self):
        print("\n===== ДАННЫЕ ОТ SERVER1 =====")
        r = self.server1.send_command("GET_SCREEN_SIZE")
        print("Размер экрана:", r)
        r = self.server1.send_command("GET_PIXEL_COLOR:100:100")
        print("Пиксель [100,100]:", r)

    def update_from_server2(self):
        print("\n===== ДАННЫЕ ОТ SERVER2 =====")
        r = self.server2.send_command("GET_PID")
        print("PID сервера:", r)
        r = self.server2.send_command("GET_THREAD_COUNT")
        print("Количество потоков:", r)

    def update_all(self):
        if self.server1.connected:
            self.update_from_server1()
        if self.server2.connected:
            self.update_from_server2()

    # ---------- Автообновление ----------

    def enable_autoupdate(self):
        if self.updater and self.updater.running:
            print("[AUTO] Автообновление уже включено.")
            return

        # создаём новый поток
        self.updater = AutoUpdater(self)
        self.updater.running = True
        self.updater.start()

        print("[AUTO] Автообновление включено.")

    def disable_autoupdate(self):
        if self.updater:
            self.updater.running = False
            print("[AUTO] Автообновление выключено.")

    # ---------- Меню ----------

    def menu(self):
        while True:
            print("\n========== КЛИЕНТСКОЕ ПРИЛОЖЕНИЕ ==========")
            print("1 — Подключиться к SERVER1")
            print("2 — Подключиться к SERVER2")
            print("3 — Отключиться от SERVER1")
            print("4 — Отключиться от SERVER2")
            print("5 — Запросить данные со всех подключенных серверов")
            print("6 — Включить автообновление")
            print("7 — Выключить автообновление")
            print("0 — ВЫХОД")
            print("===========================================")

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
                print("Завершение работы клиента.")
                break
            else:
                print("Неизвестная команда.")

# =====================================================
#                   Запуск приложения
# =====================================================

if __name__ == "__main__":
    try:
        app = ClientApp()
        app.menu()
    except KeyboardInterrupt:
        print("\nЗавершение по Ctrl+C")
        sys.exit(0)
