#!/usr/bin/env python3
import socket
import threading
from datetime import datetime
import subprocess
from PIL import Image
import os

FIFO1 = "/tmp/server1_fifo"

# ============= ЛОГИРОВАНИЕ В FIFO (доп. задание №3) =============
def log_write(text):
    try:
        with open(FIFO1, "w") as fifo:
            fifo.write(text + "\n")
    except:
        pass

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ===============================================================
#       ФУНКЦИИ ДЛЯ ПОЛУЧЕНИЯ ДАННЫХ НА LINUX (ВАРИАНТ 11)
# ===============================================================

def get_screen_size():
    """
    Чистая Linux-версия. Работает через команду X11: xrandr | grep '*'
    """
    try:
        out = subprocess.check_output("xrandr | grep '*'", shell=True).decode().strip()
        # пример: "   1920x1080     60.00*+"
        part = out.split()[0]
        w, h = part.split("x")
        return int(w), int(h)
    except:
        return -1, -1


def get_pixel_color(x, y):
    """
    Реализация через X11 — берём пиксель с экрана через `import -window root`
    (утилита ImageMagick). Она доступна в Linux.
    """
    try:
        # создаём временный файл
        tmp = "/tmp/screenshot_pixel.png"
        # команда Linux: сделать скриншот
        os.system(f"import -window root -crop 1x1+{x}+{y} {tmp}")
        img = Image.open(tmp)
        r, g, b = img.getpixel((0, 0))
        img.close()
        os.remove(tmp)
        return r, g, b
    except:
        return None


# ===============================================================
#       ХРАНЕНИЕ ПОСЛЕДНИХ ДАННЫХ (доп. задание №1)
#       Сервер возвращает значение только если оно изменилось
# ===============================================================

last_data = {}   # ключ = addr, значение = { "SIZE": (w,h), "PIXEL": (r,g,b) }


def changed(addr, key, new_value):
    """Возвращает True, если значение для клиента изменилось."""
    if addr not in last_data:
        last_data[addr] = {}
    old = last_data[addr].get(key)
    if old != new_value:
        last_data[addr][key] = new_value
        return True
    return False


# ===============================================================
#                       ОБРАБОТКА КЛИЕНТА
# ===============================================================

def handle_client(conn, addr):
    log_write(f"CONNECT {addr}")
    print(f"[SERVER1] Клиент подключился: {addr}")

    try:
        with conn:
            while True:
                data = conn.recv(4096)
                if not data:
                    break

                cmd = data.decode().strip()
                log_write(f"CMD {addr} → {cmd}")

                # ---------- GET_SCREEN_SIZE ----------
                if cmd == "GET_SCREEN_SIZE":
                    w, h = get_screen_size()
                    val = (w, h)

                    if changed(addr, "SIZE", val):
                        ans = f"TIME {now()} VALUE {w} {h}"
                    else:
                        ans = f"TIME {now()} NOCHANGE"   # доп. задание №1

                # ---------- GET_PIXEL_COLOR:x:y ----------
                elif cmd.startswith("GET_PIXEL_COLOR"):
                    try:
                        _, xs, ys = cmd.split(":")
                        x = int(xs)
                        y = int(ys)

                        w, h = get_screen_size()
                        if x < 0 or y < 0 or x >= w or y >= h:
                            ans = f"TIME {now()} ERR OUT_OF_RANGE"
                        else:
                            rgb = get_pixel_color(x, y)
                            if rgb is None:
                                ans = f"TIME {now()} ERR PIXEL_FAIL"
                            else:
                                if changed(addr, "PIXEL", rgb):
                                    r, g, b = rgb
                                    ans = f"TIME {now()} VALUE {r} {g} {b}"
                                else:
                                    ans = f"TIME {now()} NOCHANGE"
                    except:
                        ans = f"TIME {now()} ERR BAD_COMMAND"

                else:
                    ans = f"TIME {now()} ERR UNKNOWN_COMMAND"

                conn.sendall((ans + "\n").encode())
                log_write(f"ANS {addr} → {ans}")

    finally:
        log_write(f"DISCONNECT {addr}")
        print(f"[SERVER1] Клиент отключился: {addr}")


# ===============================================================
def run():
    # проверяем FIFO
    if not os.path.exists(FIFO1):
        os.mkfifo(FIFO1)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 5001))
    sock.listen()

    print("[SERVER1] Запущен на Linux с FIFO-логированием")
    log_write("START")

    while True:
        conn, addr = sock.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    run()
