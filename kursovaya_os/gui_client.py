#!/usr/bin/env python3
import PySimpleGUI as sg
import socket
import tkinter as tk

# ------------------------------------------------------------
#  Получение реального размера основного монитора
# ------------------------------------------------------------
root = tk.Tk()
root.update_idletasks()
SCREEN_W = root.winfo_screenwidth()
SCREEN_H = root.winfo_screenheight()
root.destroy()

# Настройки серверов
SERVER1_HOST = "127.0.0.1"
SERVER1_PORT = 5001

SERVER2_HOST = "127.0.0.1"
SERVER2_PORT = 5002

def send_command(cmd, host, port):
    """Отправка одной команды на указанный сервер и получение ответа."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))
        sock.sendall((cmd + "\n").encode("utf-8"))
        reply = sock.recv(4096).decode("utf-8").strip()
        sock.close()
        return reply
    except Exception as e:
        return f"Ошибка: {e}"

def send_screen_size_to_server1():
    """Передача серверу реального размера монитора"""
    cmd = f"CLIENT_SCREEN_SIZE {SCREEN_W}:{SCREEN_H}"
    return send_command(cmd, SERVER1_HOST, SERVER1_PORT)

# -------------------- GUI --------------------

layout = [
    [sg.Text("GUI-клиент", font=("Arial", 14))],

    [sg.Frame(
        "SERVER1",
        [
            [sg.Multiline("", size=(60, 6), key="-OUT1-", disabled=True)],
            [sg.Text("X:"), sg.Input("100", size=(7, 1), key="-X-"),
             sg.Text("Y:"), sg.Input("100", size=(7, 1), key="-Y-")],
            [sg.Button("Размер экрана"),
             sg.Button("Цвет пикселя"),
             sg.Button("Инициализировать экран")]
        ],
        relief=sg.RELIEF_SUNKEN,
    )],

    [sg.Frame(
        "SERVER2",
        [
            [sg.Multiline("", size=(60, 6), key="-OUT2-", disabled=True)],
            [sg.Button("PID"), sg.Button("Threads")]
        ],
        relief=sg.RELIEF_SUNKEN,
    )],

    [sg.Frame(
        "Общий запрос",
        [
            [sg.Multiline("", size=(60, 6), key="-OUT_ALL-", disabled=True)],
            [sg.Button("Оба сервера")]
        ],
    )],

    [sg.Button("Очистить вывод"), sg.Button("Выход")],
]

window = sg.Window("GUI Client", layout)

# -------------------- ОСНОВНОЙ ЦИКЛ --------------------

while True:
    event, values = window.read()

    if event in (sg.WIN_CLOSED, "Выход"):
        break

    if event == "Очистить вывод":
        window["-OUT1-"].update("")
        window["-OUT2-"].update("")
        window["-OUT_ALL-"].update("")
        continue

    # -------- ИНИЦИАЛИЗАЦИЯ ЭКРАНА SERVER1 ------------

    if event == "Инициализировать экран":
        reply = send_screen_size_to_server1()
        window["-OUT1-"].update(f"Отправка реального размера монитора: {SCREEN_W}x{SCREEN_H}\nОтвет: {reply}")

    # -------- SERVER1 ------------

    if event == "Размер экрана":
        reply = send_command("GET_SCREEN_SIZE", SERVER1_HOST, SERVER1_PORT)
        window["-OUT1-"].update(reply)

    if event == "Цвет пикселя":
        x = values["-X-"]
        y = values["-Y-"]

        if not x.isdigit() or not y.isdigit():
            window["-OUT1-"].update("Ошибка: X и Y должны быть числами")
            continue

        cmd = f"GET_PIXEL_COLOR:{x}:{y}"
        reply = send_command(cmd, SERVER1_HOST, SERVER1_PORT)
        window["-OUT1-"].update(reply)

    # -------- SERVER2 ------------

    if event == "PID":
        reply = send_command("GET_PID", SERVER2_HOST, SERVER2_PORT)
        window["-OUT2-"].update(reply)

    if event == "Threads":
        reply = send_command("GET_THREAD_COUNT", SERVER2_HOST, SERVER2_PORT)
        window["-OUT2-"].update(reply)

    # -------- ОБЩИЙ ЗАПРОС ------------

    if event == "Оба сервера":
        x = values["-X-"]
        y = values["-Y-"]

        if not x.isdigit() or not y.isdigit():
            window["-OUT_ALL-"].update("Ошибка: X и Y должны быть числами")
            continue

        size = send_command("GET_SCREEN_SIZE", SERVER1_HOST, SERVER1_PORT)
        pixel = send_command(f"GET_PIXEL_COLOR:{x}:{y}", SERVER1_HOST, SERVER1_PORT)

        pid = send_command("GET_PID", SERVER2_HOST, SERVER2_PORT)
        threads = send_command("GET_THREAD_COUNT", SERVER2_HOST, SERVER2_PORT)

        text = (
            f"SERVER1 →\n"
            f"  Размер экрана: {size}\n"
            f"  Пиксель ({x},{y}): {pixel}\n\n"
            f"SERVER2 →\n"
            f"  PID: {pid}\n"
            f"  Threads: {threads}"
        )

        window["-OUT_ALL-"].update(text)

window.close()
