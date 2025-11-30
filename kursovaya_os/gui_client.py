#!/usr/bin/env python3
import socket
import threading
import tkinter as tk
from tkinter import ttk

SERVER1_HOST = "127.0.0.1"
SERVER1_PORT = 5001

SERVER2_HOST = "127.0.0.1"
SERVER2_PORT = 5002


# ============================================================
#                 ФУНКЦИЯ ОТПРАВКИ КОМАНДЫ
# ============================================================
def send_command(cmd, host, port):
    """
    Стандартный Linux-сокет без сторонних GUI-библиотек.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        s.sendall((cmd + "\n").encode())
        reply = s.recv(4096).decode().strip()
        s.close()
        return reply
    except Exception as e:
        return f"Ошибка: {e}"


# ============================================================
#                     Класс GUI-Приложения
# ============================================================
class GUIClient:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Клиентское приложение (вариант 11, доп. задания 1,3,8)")

        # Автообновление (для доп. задания №1)
        self.auto_update = tk.BooleanVar(value=False)

        self.build_ui()

        # таймер автообновления
        self.update_interval = 2000  # 2 секунды (как в client.py)
        self.root.after(self.update_interval, self.periodic_update)

    # ============================================================
    #                           UI
    # ============================================================
    def build_ui(self):
        title = ttk.Label(self.root, text="Графический клиент (Linux, вариант 11)", font=("Arial", 14))
        title.pack(pady=10)

        # ------------ SERVER 1 ------------
        frame1 = ttk.LabelFrame(self.root, text="SERVER 1")
        frame1.pack(padx=10, pady=5, fill="x")

        self.out1 = tk.Text(frame1, width=70, height=6, state="disabled")
        self.out1.pack(padx=5, pady=5)

        xy_frame = ttk.Frame(frame1)
        xy_frame.pack()

        ttk.Label(xy_frame, text="X:").grid(row=0, column=0)
        self.x_entry = ttk.Entry(xy_frame, width=7)
        self.x_entry.insert(0, "100")
        self.x_entry.grid(row=0, column=1)

        ttk.Label(xy_frame, text="Y:").grid(row=0, column=2)
        self.y_entry = ttk.Entry(xy_frame, width=7)
        self.y_entry.insert(0, "100")
        self.y_entry.grid(row=0, column=3)

        ttk.Button(frame1, text="GET_SCREEN_SIZE", command=self.get_screen_size).pack(side="left", padx=5, pady=5)
        ttk.Button(frame1, text="GET_PIXEL_COLOR", command=self.get_pixel).pack(side="left", padx=5, pady=5)

        # ------------ SERVER 2 ------------
        frame2 = ttk.LabelFrame(self.root, text="SERVER 2")
        frame2.pack(padx=10, pady=5, fill="x")

        self.out2 = tk.Text(frame2, width=70, height=6, state="disabled")
        self.out2.pack(padx=5, pady=5)

        ttk.Button(frame2, text="GET_PID", command=self.get_pid).pack(side="left", padx=5, pady=5)
        ttk.Button(frame2, text="GET_THREAD_COUNT", command=self.get_threads).pack(side="left", padx=5, pady=5)

        # ------------ Доп. задание №1 ------------
        auto_frame = ttk.Frame(self.root)
        auto_frame.pack(pady=10)

        ttk.Checkbutton(auto_frame, text="Автообновление (доп. задание №1)", variable=self.auto_update).pack()

        # ------------ Нижняя панель ------------
        bottom = ttk.Frame(self.root)
        bottom.pack(pady=5)

        ttk.Button(bottom, text="Очистить", command=self.clear).pack(side="left", padx=5)
        ttk.Button(bottom, text="Выход", command=self.root.quit).pack(side="left", padx=5)

    # ============================================================
    #                Команды SERVER 1
    # ============================================================
    def get_screen_size(self):
        reply = send_command("GET_SCREEN_SIZE", SERVER1_HOST, SERVER1_PORT)
        self.write(self.out1, reply)

    def get_pixel(self):
        x = self.x_entry.get()
        y = self.y_entry.get()

        if not x.isdigit() or not y.isdigit():
            self.write(self.out1, "Ошибка: X и Y должны быть числами")
            return

        cmd = f"GET_PIXEL_COLOR:{x}:{y}"
        reply = send_command(cmd, SERVER1_HOST, SERVER1_PORT)
        self.write(self.out1, reply)

    # ============================================================
    #                Команды SERVER 2
    # ============================================================
    def get_pid(self):
        reply = send_command("GET_PID", SERVER2_HOST, SERVER2_PORT)
        self.write(self.out2, reply)

    def get_threads(self):
        reply = send_command("GET_THREAD_COUNT", SERVER2_HOST, SERVER2_PORT)
        self.write(self.out2, reply)

    # ============================================================
    #                  Логика доп. задания №1
    # ============================================================
    def periodic_update(self):
        if self.auto_update.get():
            # server1
            self.get_screen_size()

            x = self.x_entry.get()
            y = self.y_entry.get()
            if x.isdigit() and y.isdigit():
                self.get_pixel()

            # server2
            self.get_pid()
            self.get_threads()

        self.root.after(self.update_interval, self.periodic_update)

    # ============================================================
    #                      Вспомогательные
    # ============================================================
    def clear(self):
        self.out1.config(state="normal"); self.out1.delete("1.0", "end"); self.out1.config(state="disabled")
        self.out2.config(state="normal"); self.out2.delete("1.0", "end"); self.out2.config(state="disabled")

    def write(self, widget, text):
        widget.config(state="normal")
        widget.insert("end", text + "\n")
        widget.config(state="disabled")

    # ============================================================
    def run(self):
        self.root.mainloop()


# ============================================================
#                       Запуск
# ============================================================
if __name__ == "__main__":
    app = GUIClient()
    app.run()
