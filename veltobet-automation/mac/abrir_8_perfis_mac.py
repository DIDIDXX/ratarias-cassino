#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mac: Abre 8 janelas do Chrome com perfis separados + proxy,
organizadas em tiles (4 em cima, 4 embaixo).
"""

import os
import subprocess
import time

# ==========================================
# CONFIGURAÇÕES
# ==========================================
URL = "https://www.veltobet.com/s/?agentid=11600257"
QUANTIDADE = 8

# Proxy (igual ao do Windows)
PROXY_HOST = "global.rotgb.711proxy.com"
PROXY_PORT = "10000"
PROXY_USER = "USER572919-zone-custom-region-BR"
PROXY_PASS = "7c14f7"
PROXY_URL = f"http://{PROXY_USER}:{PROXY_PASS}@{PROXY_HOST}:{PROXY_PORT}"

# Tela
SCREEN_W = 1920
SCREEN_H = 1080
COLS = 4
ROWS = 2

win_w = SCREEN_W // COLS
win_h = SCREEN_H // ROWS


def abrir_chrome_com_perfil(index):
    """Abre uma instância do Chrome com perfil separado e proxy."""
    profile_dir = os.path.join(
        os.path.dirname(__file__),
        f"chrome_profiles_mac/profile_{index}"
    )
    os.makedirs(profile_dir, exist_ok=True)

    col = index % COLS
    row = index // COLS
    x = col * win_w
    y = row * win_h

    # Chrome no Mac
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

    cmd = [
        chrome_path,
        f"--user-data-dir={profile_dir}",
        "--new-window",
        f"--window-position={x},{y}",
        f"--window-size={win_w},{win_h}",
        f"--proxy-server={PROXY_URL}",
        "--no-first-run",
        "--no-default-browser-check",
        URL
    ]

    subprocess.Popen(cmd)
    print(f"[Perfil {index+1}] Abrerto em: x={x}, y={y} | Proxy ativo")


def organizar_janelas_applescript():
    """Usa AppleScript para organizar as janelas do Chrome em tiles."""
    script = f'''
    tell application "Google Chrome"
        activate
        set winList to windows
        set countW to count of winList
        if countW < {QUANTIDADE} then
            display notification "Aguardando janelas..." with title "Veltobet Mac"
            return
        end if
        
        set cols to {COLS}
        set rows to {ROWS}
        set winW to {win_w}
        set winH to {win_h}
        
        repeat with i from 1 to countW
            set w to item i of winList
            set colIndex to (i - 1) mod cols
            set rowIndex to (i - 1) div cols
            set newX to colIndex * winW
            set newY to rowIndex * winH
            set bounds of w to {{newX, newY, newX + winW, newY + winH}}
        end repeat
    end tell
    '''
    subprocess.run(['osascript', '-e', script], capture_output=True)
    print("Janelas organizadas via AppleScript!")


def main():
    print("=" * 60)
    print("Veltobet Mac - Abrir 8 Perfis com Proxy")
    print("=" * 60)

    print(f"\nAbrindo {QUANTIDADE} janelas do Chrome...")
    for i in range(QUANTIDADE):
        abrir_chrome_com_perfil(i)
        time.sleep(1.2)

    print("\nAguardando 5 segundos para carregar...")
    time.sleep(5)

    print("\nOrganizando janelas...")
    organizar_janelas_applescript()

    print("\n" + "=" * 60)
    print("PRONTO! 8 perfis abertos e organizados.")
    print("Faça login/manualize cada conta.")
    print("=" * 60)


if __name__ == "__main__":
    main()
