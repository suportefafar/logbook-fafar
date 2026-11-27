"""Instala o LogBook para o usuário atual do Windows."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from urllib.parse import urlparse


def main():
    import winreg

    root = tk.Tk()
    root.title("Instalar LogBook Fafar")
    root.resizable(False, False)
    fields = {}
    for row, (key, label) in enumerate((
        ("process", "Nome do programa monitorado (ex.: notepad.exe)"),
        ("url", "URL HTTPS da API da intranet"),
        ("token", "Token da estação"),
    )):
        ttk.Label(root, text=label).grid(row=row * 2, column=0, sticky="w", padx=12, pady=(10, 0))
        entry = ttk.Entry(root, width=60, show="*" if key == "token" else "")
        entry.grid(row=row * 2 + 1, column=0, padx=12, pady=(0, 4))
        fields[key] = entry

    def install():
        values = {key: widget.get().strip() for key, widget in fields.items()}
        url = urlparse(values["url"])
        if not values["process"] or any(c in values["process"] for c in '/\\'):
            messagebox.showerror("Configuração inválida", "Informe apenas o nome do processo, por exemplo programa.exe.", parent=root)
            return
        if url.scheme.lower() != "https" or not url.netloc or not values["token"]:
            messagebox.showerror("Configuração inválida", "Informe a URL HTTPS da API e o token da estação.", parent=root)
            return
        try:
            base = Path(os.environ["LOCALAPPDATA"]) / "logbook-fafar"
            app = base / "app"
            app.mkdir(parents=True, exist_ok=True)
            source = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
            for name in ("logbook.exe", "logbook_agent.exe"):
                shutil.copy2(str(source / name), str(app / name))
            config = base / "config.json"
            with config.open("w", encoding="utf-8") as config_file:
                json.dump(values, config_file, ensure_ascii=False)
            agent = app / "logbook_agent.exe"
            command = subprocess.list2cmdline([str(agent), "--config", str(config)])
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
                winreg.SetValueEx(key, "LogBook Fafar", 0, winreg.REG_SZ, command)
            subprocess.Popen([str(agent), "--config", str(config)], cwd=str(app))
        except (OSError, KeyError, ValueError) as error:
            messagebox.showerror("Erro na instalação", str(error), parent=root)
            return
        messagebox.showinfo("Instalação concluída", "O agente foi iniciado e será iniciado ao entrar no Windows. O token é armazenado no perfil do usuário.", parent=root)
        root.destroy()

    ttk.Button(root, text="Instalar", command=install).grid(row=6, column=0, pady=12)
    root.mainloop()


if __name__ == "__main__":
    main()
