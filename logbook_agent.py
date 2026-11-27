"""Monitor da sessão e sincronizador de submissões."""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

import psutil

from logbook import database_path
from logbook_storage import Storage


def synchronize(storage, url, token):
    if not url or not token:
        return
    for submission_id, body in storage.pending():
        request = urllib.request.Request(url, data=body.encode("utf-8"), method="POST", headers={
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "Idempotency-Key": submission_id,
        })
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                result = json.load(response)
                data = result["data"]
                if response.status in (200, 201) and data["client_submission_id"] == submission_id and data.get("id"):
                    storage.mark_synced(submission_id, str(data["id"]))
        except (OSError, ValueError, KeyError, urllib.error.URLError):
            return


def running(name):
    for process in psutil.process_iter(["name"]):
        try:
            if (process.info["name"] or "").lower() == name.lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return False


def main():
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = (ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p)
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        mutex = kernel32.CreateMutexW(None, False, "Local\\LogBookFafarAgent")
        if not mutex:
            raise ctypes.WinError(ctypes.get_last_error())
        if ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
            return
    parser = argparse.ArgumentParser()
    parser.add_argument("--process", help="Nome exato do processo monitorado")
    parser.add_argument("--url", default=os.environ.get("LOGBOOK_API_URL"))
    parser.add_argument("--config", help="Arquivo JSON de configuração")
    args = parser.parse_args()
    config = {}
    if args.config:
        with open(args.config, encoding="utf-8") as config_file:
            config = json.load(config_file)
    process_name = args.process or config.get("process")
    if not process_name:
        parser.error("informe --process ou um arquivo --config com process")
    url = args.url or config.get("url")
    token = os.environ.get("LOGBOOK_API_TOKEN") or config.get("token")
    storage = Storage(database_path())
    observed = False
    last_sync = 0
    while True:
        current = running(process_name)
        if observed and not current:
            if getattr(sys, "frozen", False):
                command = [os.path.join(os.path.dirname(sys.executable), "logbook.exe")]
            else:
                command = [sys.executable, os.path.join(os.path.dirname(__file__), "logbook.py")]
            subprocess.Popen(command + ["form", "--trigger", "process_exit"])
        observed = current
        if time.monotonic() - last_sync >= 30:
            synchronize(storage, url, token)
            last_sync = time.monotonic()
        time.sleep(2)


if __name__ == "__main__":
    main()
