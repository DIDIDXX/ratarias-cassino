import json
import os
import threading
import time
import tkinter as tk
from tkinter import messagebox

import pyautogui
import pyperclip
import win32con
import win32gui

# ==========================================
# CONFIGURAÇÕES PADRÃO
# ==========================================
DEFAULT_CONFIG = {
    "url": "https://app.aposta1.bet.br/",
    "quantidade_contas": 4,
    "delay_entre_janelas_ms": 80,
    "titulo_janela_contem": "Aposta1",
}

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config_cupom.json")


def carregar_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            config = json.load(f)
            for k, v in DEFAULT_CONFIG.items():
                if k not in config:
                    config[k] = v
            return config
    return DEFAULT_CONFIG.copy()


def salvar_config(config):
    with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


# ==========================================
# FUNÇÕES DE AUTOMAÇÃO
# ==========================================
def listar_janelas_chrome(titulo_contem=""):
    janelas = []

    def enum_cb(hwnd, extra):
        if not win32gui.IsWindowVisible(hwnd):
            return
        titulo = win32gui.GetWindowText(hwnd)
        if "chrome" in titulo.lower() or "google" in titulo.lower():
            if not titulo_contem or titulo_contem.lower() in titulo.lower():
                janelas.append((hwnd, titulo))

    win32gui.EnumWindows(enum_cb, None)
    return janelas


def trazer_janela_para_frente(hwnd):
    if win32gui.IsIconic(hwnd):
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    win32gui.SetForegroundWindow(hwnd)


# ==========================================
# GERENCIADOR DE JANELAS
# ==========================================
class CupomMasterFast:
    def __init__(self, config):
        self.config = config
        self.janelas_fixadas = []

    def detectar_janelas(self):
        janelas = listar_janelas_chrome(self.config["titulo_janela_contem"])
        if not janelas:
            janelas = listar_janelas_chrome("")
        return janelas

    def fixar_janelas(self, handles_titulos):
        self.janelas_fixadas = handles_titulos[:self.config["quantidade_contas"]]

    def abrir_navegadores(self):
        import subprocess
        url = self.config["url"]
        qtd = self.config["quantidade_contas"]
        self.janelas_fixadas = []

        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        chrome_path = None
        for p in chrome_paths:
            if os.path.exists(p):
                chrome_path = p
                break

        if not chrome_path:
            return 0

        for i in range(qtd):
            profile_dir = os.path.join(os.path.dirname(__file__), f"chrome_profile_{i}")
            os.makedirs(profile_dir, exist_ok=True)
            subprocess.Popen([
                chrome_path,
                f"--user-data-dir={profile_dir}",
                "--new-window",
                url
            ])
            time.sleep(1.0)

        time.sleep(2)
        janelas = self.detectar_janelas()
        self.janelas_fixadas = janelas[:qtd]
        return len(self.janelas_fixadas)

    def enviar_para_todas(self, texto):
        if not self.janelas_fixadas:
            return False, "Nenhuma janela fixada!"

        # Copia pro clipboard uma vez
        pyperclip.copy(texto)
        time.sleep(0.08)

        erros = []
        for idx, (hwnd, titulo) in enumerate(self.janelas_fixadas):
            try:
                # 1. Traz Chrome para frente e espera ele ganhar foco real
                trazer_janela_para_frente(hwnd)
                time.sleep(0.15)

                # 2. Cola (Ctrl+V) via pyautogui
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(0.05)

                # 3. Aperta Enter
                pyautogui.press('enter')
                time.sleep(0.05)

                # 4. Delay entre contas
                time.sleep(self.config["delay_entre_janelas_ms"] / 1000.0)

            except Exception as e:
                erros.append(f"Conta {idx+1}: {e}")

        if erros:
            return False, "\n".join(erros)
        return True, f"Enviado para {len(self.janelas_fixadas)} contas!"


# ==========================================
# INTERFACE TKINTER
# ==========================================
class PainelControle:
    def __init__(self, master, cm):
        self.master = master
        self.cm = cm
        master.title("CUPOM MASTER v2 - ULTRA RAPIDO")
        master.geometry("520x420")
        master.attributes("-topmost", True)
        master.resizable(False, False)
        master.configure(bg="#0d0d0d")

        tk.Label(
            master, text="CUPOM MASTER v2", font=("Segoe UI", 20, "bold"),
            bg="#0d0d0d", fg="#00ff88"
        ).pack(pady=(15, 0))

        tk.Label(
            master, text="ULTRA RAPIDO - Cola nas contas em menos de 1 segundo",
            font=("Segoe UI", 9), bg="#0d0d0d", fg="#aaaaaa"
        ).pack(pady=(0, 5))

        frame_janelas = tk.Frame(master, bg="#0d0d0d")
        frame_janelas.pack(fill="x", padx=20, pady=10)

        tk.Label(
            frame_janelas, text="JANELAS FIXADAS (Contas Ativas):",
            font=("Segoe UI", 10, "bold"), bg="#0d0d0d", fg="#00aaff", anchor="w"
        ).pack(fill="x")

        self.listbox = tk.Listbox(
            frame_janelas, height=6, font=("Consolas", 9),
            bg="#1a1a1a", fg="#00ff88", selectbackground="#005522",
            relief="flat", highlightthickness=1, highlightcolor="#00ff88"
        )
        self.listbox.pack(fill="x", pady=5)

        frame_btns_jan = tk.Frame(master, bg="#0d0d0d")
        frame_btns_jan.pack(pady=5)

        tk.Button(
            frame_btns_jan, text="Detectar Janelas Abertas", font=("Segoe UI", 9),
            bg="#1a5fb4", fg="white", command=self.detectar_janelas,
            relief="flat", padx=12, pady=5, cursor="hand2"
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_btns_jan, text="Abrir Novos Navegadores", font=("Segoe UI", 9),
            bg="#1a5fb4", fg="white", command=self.abrir_navegadores,
            relief="flat", padx=12, pady=5, cursor="hand2"
        ).pack(side=tk.LEFT, padx=3)

        frame_input = tk.Frame(master, bg="#0d0d0d")
        frame_input.pack(pady=15)

        tk.Label(
            frame_input, text="DIGITE O CUPOM:", font=("Segoe UI", 10, "bold"),
            bg="#0d0d0d", fg="#ffffff"
        ).pack()

        self.entry = tk.Entry(
            frame_input, font=("Segoe UI", 28), width=18,
            bg="#1a1a1a", fg="#00ff88", insertbackground="#00ff88",
            justify="center", relief="flat"
        )
        self.entry.pack(pady=5)
        self.entry.bind("<Return>", self.on_aplicar)
        self.entry.focus_set()

        frame_main = tk.Frame(master, bg="#0d0d0d")
        frame_main.pack(pady=5)

        self.btn_aplicar = tk.Button(
            frame_main, text="APLICAR (ENTER)", font=("Segoe UI", 14, "bold"),
            bg="#00ff88", fg="#000000", activebackground="#00cc6a",
            command=lambda: self.on_aplicar(None), cursor="hand2",
            padx=25, pady=10, relief="flat"
        )
        self.btn_aplicar.pack(side=tk.LEFT, padx=5)

        tk.Button(
            frame_main, text="COLAR", font=("Segoe UI", 11),
            bg="#333333", fg="#ffffff", activebackground="#444444",
            command=self.colar_clipboard, cursor="hand2",
            padx=15, pady=10, relief="flat"
        ).pack(side=tk.LEFT, padx=5)

        self.lbl_status = tk.Label(
            master, text="Status: Pronto. Fixe as janelas primeiro.",
            font=("Segoe UI", 9), bg="#0d0d0d", fg="#ffaa00"
        )
        self.lbl_status.pack(pady=5)

        frame_menu = tk.Frame(master, bg="#0d0d0d")
        frame_menu.pack(pady=10)

        tk.Button(
            frame_menu, text="Config", font=("Segoe UI", 8),
            bg="#333333", fg="#cccccc", command=self.abrir_config,
            relief="flat", padx=10
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_menu, text="Limpar Fixacao", font=("Segoe UI", 8),
            bg="#552222", fg="#cccccc", command=self.limpar_fixacao,
            relief="flat", padx=10
        ).pack(side=tk.LEFT, padx=3)

        self.atualizar_lista_janelas()

    def detectar_janelas(self):
        janelas = self.cm.detectar_janelas()
        if not janelas:
            messagebox.showwarning("Nenhuma janela", "Nenhuma janela do Chrome encontrada.\nAbra o Chrome nas contas primeiro.")
            return

        if self.cm.janelas_fixadas:
            resp = messagebox.askyesno(
                "Substituir?",
                f"Ja existem {len(self.cm.janelas_fixadas)} janelas fixadas.\nDeseja substituir pelas detectadas agora?"
            )
            if not resp:
                return

        self.cm.fixar_janelas(janelas)
        self.atualizar_lista_janelas()
        self.lbl_status.config(
            text=f"Status: {len(self.cm.janelas_fixadas)} janelas fixadas! Pronto pra aplicar.",
            fg="#00ff88"
        )

    def abrir_navegadores(self):
        self.lbl_status.config(text="Status: Abrindo Chrome...", fg="#ffaa00")
        self.master.update()
        qtd = self.cm.abrir_navegadores()
        self.atualizar_lista_janelas()
        self.lbl_status.config(
            text=f"Status: {qtd} navegadores abertos! Faca login nas contas.",
            fg="#00ff88"
        )

    def limpar_fixacao(self):
        self.cm.janelas_fixadas = []
        self.atualizar_lista_janelas()
        self.lbl_status.config(text="Status: Fixacao limpa. Detecte novamente.", fg="#ffaa00")

    def colar_clipboard(self):
        try:
            texto = pyperclip.paste()
            self.entry.delete(0, tk.END)
            self.entry.insert(0, texto)
            self.entry.focus_set()
        except Exception as e:
            messagebox.showerror("Erro", f"Clipboard:\n{e}")

    def on_aplicar(self, event):
        texto = self.entry.get().strip()
        if not texto:
            return
        if not self.cm.janelas_fixadas:
            messagebox.showwarning("Aviso", "Nenhuma janela fixada!\nClique em 'Detectar Janelas Abertas' primeiro.")
            return

        self.lbl_status.config(text=f"Enviando '{texto}'...", fg="#00aaff")
        self.master.update()

        def enviar():
            ok, msg = self.cm.enviar_para_todas(texto)
            cor = "#00ff88" if ok else "#ff3333"
            self.master.after(0, lambda: self.lbl_status.config(text=f"Status: {msg}", fg=cor))
            self.master.after(0, lambda: self.entry.delete(0, tk.END))
            self.master.after(0, lambda: self.entry.focus_set())

        threading.Thread(target=enviar, daemon=True).start()

    def atualizar_lista_janelas(self):
        self.listbox.delete(0, tk.END)
        if not self.cm.janelas_fixadas:
            self.listbox.insert(tk.END, " (Nenhuma janela fixada)")
            return
        for idx, (hwnd, titulo) in enumerate(self.cm.janelas_fixadas, 1):
            self.listbox.insert(tk.END, f"  #{idx} | {titulo[:50]}")

    def abrir_config(self):
        ConfigDialog(self.master, self.cm)


class ConfigDialog:
    def __init__(self, parent, cm):
        self.cm = cm
        self.top = tk.Toplevel(parent)
        self.top.title("Configuracoes")
        self.top.geometry("480x350")
        self.top.configure(bg="#0d0d0d")
        self.top.transient(parent)
        self.top.grab_set()

        campos = [
            ("URL:", "url"),
            ("Quantidade de Contas:", "quantidade_contas"),
            ("Delay entre janelas (ms):", "delay_entre_janelas_ms"),
            ("Titulo da janela deve conter:", "titulo_janela_contem"),
        ]

        self.entries = {}
        for label_text, key in campos:
            f = tk.Frame(self.top, bg="#0d0d0d")
            f.pack(fill="x", padx=15, pady=8)
            tk.Label(f, text=label_text, font=("Segoe UI", 9), bg="#0d0d0d", fg="#cccccc", anchor="w").pack(fill="x")
            val = str(self.cm.config.get(key, ""))
            e = tk.Entry(f, font=("Segoe UI", 10), bg="#1a1a1a", fg="#ffffff", insertbackground="#ffffff", relief="flat")
            e.insert(0, val)
            e.pack(fill="x", pady=(3, 0), ipady=4)
            self.entries[key] = e

        btn_frame = tk.Frame(self.top, bg="#0d0d0d")
        btn_frame.pack(pady=15)

        tk.Button(
            btn_frame, text="Salvar", font=("Segoe UI", 10, "bold"),
            bg="#00ff88", fg="#000000", command=self.salvar,
            relief="flat", padx=25, pady=6
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="Cancelar", font=("Segoe UI", 10),
            bg="#333333", fg="#ffffff", command=self.top.destroy,
            relief="flat", padx=25, pady=6
        ).pack(side=tk.LEFT, padx=5)

    def salvar(self):
        try:
            self.cm.config["url"] = self.entries["url"].get().strip()
            self.cm.config["quantidade_contas"] = int(self.entries["quantidade_contas"].get().strip())
            self.cm.config["delay_entre_janelas_ms"] = int(self.entries["delay_entre_janelas_ms"].get().strip())
            self.cm.config["titulo_janela_contem"] = self.entries["titulo_janela_contem"].get().strip()
            salvar_config(self.cm.config)
            messagebox.showinfo("Salvo", "Configuracoes salvas!")
            self.top.destroy()
        except ValueError as e:
            messagebox.showerror("Erro", f"Valor invalido:\n{e}")


# ==========================================
# EXECUÇÃO
# ==========================================
if __name__ == "__main__":
    config = carregar_config()
    cm = CupomMasterFast(config)

    root = tk.Tk()
    app = PainelControle(root, cm)

    root.mainloop()
