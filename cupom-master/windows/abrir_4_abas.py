import os
import subprocess
import time

# ==========================================
# CONFIGURAÇÕES
# ==========================================
URL = "https://app.aposta1.bet.br/"
QUANTIDADE = 4

# Resolução da tela (ajuste se for diferente)
SCREEN_W = 1920
SCREEN_H = 1080

# Layout: 2 em cima, 2 embaixo
COLS = 2
ROWS = 2

# ==========================================
# CÁLCULO DAS POSIÇÕES
# ==========================================
win_w = SCREEN_W // COLS
win_h = SCREEN_H // ROWS

# ==========================================
# ABRIR CHROMES
# ==========================================
chrome_paths = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

chrome_path = None
for path in chrome_paths:
    if os.path.exists(path):
        chrome_path = path
        break

if not chrome_path:
    print("ERRO: Chrome nao encontrado!")
    print("Verifique se o Chrome esta instalado.")
    input("Pressione ENTER para sair...")
    exit(1)

print("=" * 50)
print("   ABRINDO 4 ABAS DO APOSTA1")
print("=" * 50)
print()

for i in range(QUANTIDADE):
    # Perfil separado pra cada conta
    profile_dir = os.path.join(os.path.dirname(__file__), f"chrome_profile_{i}")
    os.makedirs(profile_dir, exist_ok=True)

    # Calcula posição
    col = i % COLS
    row = i // COLS
    x = col * win_w
    y = row * win_h

    print(f"[Conta {i+1}] Abrindo em: x={x}, y={y} | tamanho: {win_w}x{win_h}")

    subprocess.Popen([
        chrome_path,
        f"--user-data-dir={profile_dir}",
        "--new-window",
        f"--window-position={x},{y}",
        f"--window-size={win_w},{win_h}",
        URL
    ])

    time.sleep(1.0)  # pequena pausa entre cada um

print()
print("=" * 50)
print("   PRONTO! 4 janelas abertas.")
print("   Agora faca login em cada uma.")
print("=" * 50)
print()
input("Pressione ENTER para fechar esta janela...")
