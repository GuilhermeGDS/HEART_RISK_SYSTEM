import threading
import time
import socket
import traceback
import os
import urllib.request
import uvicorn

from api import app
import client_gui

LOGFILE = "heart_risk_log.txt"


def log(msg: str):
    try:
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass


def find_free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    addr, port = s.getsockname()
    s.close()
    return port


def run_api(port: int):
    try:
        log(f"[API] Iniciando uvicorn na porta {port} ...")
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=port,
            log_level="warning",
            log_config=None,
            access_log=False,
        )
        log("[API] uvicorn encerrou (inesperado).")
    except Exception:
        log("[API] EXCECAO ao iniciar uvicorn:")
        log(traceback.format_exc())


def wait_api(port: int, timeout_sec=15):
    url = f"http://127.0.0.1:{port}/"
    start = time.time()
    while time.time() - start < timeout_sec:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    log("[API] OK - respondeu /")
                    return True
        except Exception:
            time.sleep(0.3)
    log("[API] NAO SUBIU a tempo.")
    return False


if __name__ == "__main__":
    # limpa log
    try:
        with open(LOGFILE, "w", encoding="utf-8") as f:
            f.write("")
    except Exception:
        pass

    port = find_free_port()
    log(f"[APP] Porta escolhida: {port}")

    threading.Thread(target=run_api, args=(port,), daemon=True).start()
    ok = wait_api(port, timeout_sec=15)

    # passa a URL da API pra GUI (mesmo se não subir, a GUI abre)
    api_base = f"http://127.0.0.1:{port}"
    client_gui.main(api_base=api_base, api_ok=ok)
