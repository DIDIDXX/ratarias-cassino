#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para criar 8 perfis no ixBrowser, abrir todos em tiles (4x2),
e executar registro automático em cada um simultaneamente.
Enviar todos os dados para o Telegram no final.
"""

import sys
import time
import random
import threading
import requests
import pyperclip

from ixbrowser_local_api import IXBrowserClient
from ixbrowser_local_api import Profile, Preference, Fingerprint, Proxy, Consts
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# URL alvo
TARGET_URL = "https://www.veltobet.com/s/?agentid=11600257"

# XPaths
XPATH_FECHAR_DIALOG = "/html/body/div[2]/div/div[2]/div/div[2]/div[3]"
XPATH_REGISTRAR = "/html/body/div[1]/div/div/div/div/div[1]/header/div/div[2]/button[2]"
XPATH_CHECKBOX_1 = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/div[4]/div[1]/div"
XPATH_CHECKBOX_2 = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/div[4]/div[2]/div"
XPATH_BTN_CADASTRAR = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/button/span[3]"
XPATH_HEADER_BTN = "/html/body/div[1]/div/div/div/div/div[1]/header/div/div[2]/div/div[1]/div[2]/button"
XPATH_INPUT_NUMERO = "/html/body/div[1]/div/div/div/div/main/div/div/div/div[2]/div[3]/div/div/div[4]/input"
XPATH_BTN_CONFIRMAR = "/html/body/div[1]/div/div/div/div/main/div/div/div/div[2]/div[8]/button"
XPATH_BTN_FINAL = "/html/body/div/div/div[2]/div[2]/button"

# Proxy settings
PROXY_HOST = "global.rotgb.711proxy.com"
PROXY_PORT = "10000"
PROXY_USER = "USER572919-zone-custom-region-BR"
PROXY_PASS = "7c14f7"

# Telegram
TELEGRAM_BOT_TOKEN = "8755403963:AAFpHHVXMujliJmmzDKK44ZMT4fN4l4haS8"
TELEGRAM_USERNAME = "didixxcrypto"
TELEGRAM_CHAT_ID = None

# Lista de nomes
NOMES = [
    "rodrigo", "mariana", "joao", "ana", "lucas", "juliana", "pedro", "carla",
    "gabriel", "fernanda", "matheus", "patricia", "rafael", "amanda", "bruno",
    "camila", "thiago", "larissa", "felipe", "vanessa", "diego", "natalia",
    "leonardo", "bianca", "igor", "diana", "marcelo", "sabrina", "ricardo",
    "aline", "eduardo", "jessica", "gustavo", "paula", "andre", "renata",
    "vitor", "luana", "daniel", "cristina", "henrique", "leticia", "alexandre",
    "beatriz", "marcos", "isabela", "fabio", "daniela", "jorge", "raquel",
    "roberto", "simone", "cesar", "monica", "sergio", "eliane", "antonio",
    "vera", "luiz", "luciana", "mario", "tatiana", "claudio", "adriana",
    "francisco", "silvia", "nelson", "rosangela", "carlos", "sandra", "jose",
    "marcia", "paulo", "elaine", "marco", "milena", "wagner", "cristiane",
    "evandro", "karina", "gilberto", "viviane", "ernesto", "debora", "orlando",
    "teresa", "alberto", "regina", "mauro", "sueli", "samuel", "miriam",
    "fernando", "angela", "murilo", "helena", "arthur", "manuela", "davi",
    "lorena", "enzo", "yasmin"
]

resultados_lock = threading.Lock()
resultados_gerais = []


def resolve_chat_id():
    global TELEGRAM_CHAT_ID
    if TELEGRAM_CHAT_ID:
        return TELEGRAM_CHAT_ID
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
        r = requests.get(url, timeout=15)
        data = r.json()
        if data.get("ok"):
            for update in data.get("result", []):
                msg = update.get("message") or update.get("callback_query", {}).get("message")
                if msg:
                    user = msg.get("from", {})
                    if user.get("username", "").lower() == TELEGRAM_USERNAME.lower():
                        TELEGRAM_CHAT_ID = msg["chat"]["id"]
                        return TELEGRAM_CHAT_ID
    except Exception:
        pass
    return None


def enviar_telegram_lote(mensagens):
    chat_id = resolve_chat_id()
    if not chat_id:
        print("Não foi possível enviar Telegram: chat_id não resolvido.")
        return
    texto_final = "\n\n".join(mensagens)
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": chat_id, "text": texto_final, "parse_mode": "Markdown"}
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code == 200:
            print("Resumo enviado ao Telegram.")
        else:
            print("Falha ao enviar Telegram:", r.text)
    except Exception as e:
        print("Erro ao enviar Telegram:", e)


def gerar_credenciais():
    nome = random.choice(NOMES)
    numero = str(random.randint(1, 999)).zfill(3)
    email = f"{nome}{numero}@gmail.com"
    senha = f"{nome}123"
    return email, senha, nome


def js_click(driver, element):
    driver.execute_script("arguments[0].click();", element)


def esperar_e_clicar(driver, xpath, timeout=15):
    wait = WebDriverWait(driver, timeout)
    el = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    try:
        el.click()
    except Exception:
        js_click(driver, el)
    return el


def criar_perfil(client, nome, email):
    p = Profile()
    p.random_color()
    p.name = nome
    p.note = email  # marcação com o email usado no registro
    proxy = Proxy()
    proxy.change_to_custom_mode(Consts.PROXY_TYPE_HTTP, PROXY_HOST, PROXY_PORT,
                                 proxy_user=PROXY_USER, proxy_password=PROXY_PASS)
    p.proxy_config = proxy
    preference = Preference()
    preference.open_url = TARGET_URL
    preference.load_profile_info_page = 0
    p.preference_config = preference
    fingerprint = Fingerprint()
    fingerprint.language_type = 2
    fingerprint.language = 'pt'
    p.fingerprint_config = fingerprint
    result = client.create_profile(p)
    if result is None:
        return None
    if isinstance(result, dict):
        return result.get("profile_id")
    return result


def executar_registro_perfil(open_result, perfil_num, profile_id, email, senha):
    """Executa registro em um perfil específico."""
    print(f"[Perfil {perfil_num} | ID {profile_id}] Credenciais: {email} / {senha}")

    # Aguarda Chrome estar pronto
    time.sleep(8)
    
    driver = None
    for tentativa in range(3):
        try:
            web_driver_path = open_result["webdriver"]
            debugging_address = open_result["debugging_address"]
            chrome_options = Options()
            chrome_options.add_experimental_option("debuggerAddress", debugging_address)
            driver = Chrome(service=Service(web_driver_path), options=chrome_options)
            break
        except Exception as e:
            print(f"[Perfil {perfil_num} | ID {profile_id}] Tentativa {tentativa+1}/3 falhou: {e}")
            time.sleep(5)
    
    if driver is None:
        print(f"[Perfil {perfil_num} | ID {profile_id}] Não conseguiu conectar ao Chrome após 3 tentativas.")
        return None

    try:
        time.sleep(5)

        # Fechar diálogo
        try:
            js_click(driver, WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.XPATH, XPATH_FECHAR_DIALOG))
            ))
            time.sleep(1.5)
        except Exception:
            pass

        # Clicar Registrar
        esperar_e_clicar(driver, XPATH_REGISTRAR)
        time.sleep(2)

        # Preencher formulário
        try:
            campo_email = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='email']"))
            )
            campo_email.clear()
            campo_email.send_keys(email)
            campo_senha = driver.find_element(By.XPATH, "//input[@type='password']")
            campo_senha.clear()
            campo_senha.send_keys(senha)
        except Exception:
            pass

        # Checkboxes
        for xp in [XPATH_CHECKBOX_1, XPATH_CHECKBOX_2]:
            try:
                esperar_e_clicar(driver, xp, timeout=5)
                time.sleep(0.3)
            except Exception:
                pass
        time.sleep(1)

        # Cadastre-se
        try:
            span = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, XPATH_BTN_CADASTRAR))
            )
            botao = span.find_element(By.XPATH, "..")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", botao)
        except Exception as e:
            print(f"[Perfil {perfil_num}] Erro ao clicar Cadastre-se: {e}")
            driver.quit()
            return None

        print(f"[Perfil {perfil_num}] Cadastre-se clicado!")
        time.sleep(6)

        # Header btn
        try:
            esperar_e_clicar(driver, XPATH_HEADER_BTN, timeout=10)
            time.sleep(2)
        except Exception:
            pass
        time.sleep(2)

        # Input número
        try:
            campo_num = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, XPATH_INPUT_NUMERO))
            )
            numero = str(random.randint(20, 29))
            campo_num.clear()
            campo_num.send_keys(numero)
            print(f"[Perfil {perfil_num}] Número digitado: {numero}")
        except Exception:
            pass

        # Confirmar
        try:
            esperar_e_clicar(driver, XPATH_BTN_CONFIRMAR, timeout=10)
            time.sleep(2)
        except Exception:
            pass

        # Botão final
        try:
            esperar_e_clicar(driver, XPATH_BTN_FINAL, timeout=10)
            time.sleep(2)
        except Exception:
            pass

        time.sleep(3)

        # Copiar texto
        texto_copiado = None
        try:
            botoes_copiar = driver.find_elements(By.XPATH,
                "//button[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'copiar')]")
            if not botoes_copiar:
                botoes_copiar = driver.find_elements(By.XPATH,
                    "//button[contains(@class, 'copy') or contains(@title, 'copiar')]")
            if botoes_copiar:
                js_click(driver, botoes_copiar[0])
                time.sleep(1)
                texto_copiado = pyperclip.paste()
            else:
                inputs = driver.find_elements(By.XPATH, "//input[@type='text' and @readonly]")
                if inputs:
                    texto_copiado = inputs[0].get_attribute("value")
        except Exception:
            pass

        driver.quit()

        print(f"[Perfil {perfil_num} | ID {profile_id}] Concluído. PIX: {texto_copiado[:30] if texto_copiado else 'N/A'}...")

        return {
            "perfil_num": perfil_num,
            "profile_id": profile_id,
            "email": email,
            "senha": senha,
            "pix": texto_copiado or "N/A"
        }

    except Exception as e:
        print(f"[Perfil {perfil_num} | ID {profile_id}] Erro geral: {e}")
        driver.quit()
        return None


def main():
    print("=" * 60)
    print("ixBrowser - Registro em Massa (8 Perfis)")
    print("=" * 60)

    client = IXBrowserClient()
    client.show_request_log = False

    # 1) Criar 8 perfis (gera email antes para salvar na note)
    print("\n[1/4] Criando 8 perfis...")
    profile_ids = []
    credenciais_list = []
    for i in range(1, 9):
        nome = f"Massa {i:02d}"
        email, senha, _ = gerar_credenciais()
        pid = criar_perfil(client, nome, email)
        if pid:
            profile_ids.append(pid)
            credenciais_list.append((email, senha))
            print(f"  Perfil {i}/8 criado: ID={pid} | Email: {email}")
        else:
            print(f"  Falha ao criar perfil {i}")
            credenciais_list.append((None, None))
        time.sleep(0.5)

    if not profile_ids:
        print("Nenhum perfil criado. Encerrando.")
        sys.exit(1)

    # 2) Abrir todos
    print("\n[2/4] Abrindo perfis...")
    open_results = []
    for pid in profile_ids:
        result = client.open_profile(pid, cookies_backup=False, load_profile_info_page=False)
        if result:
            open_results.append(result)
            print(f"  Perfil {pid} aberto.")
        else:
            print(f"  Erro ao abrir perfil {pid}")
        time.sleep(1)

    # 3) Aguardar todos os Chromes inicializarem
    print("\n[3/4] Aguardando 15 segundos para todos os Chromes inicializarem...")
    time.sleep(15)
    
    # 4) Organizar tiles
    print("[4/4] Organizando janelas em tiles (4x2)...")
    client.arrange_tile_opened_profile(per_line_number_of_profiles=4, layout=1, adaptive=1)
    print("  Janelas organizadas!")

    # 5) Executar registro em paralelo
    print("\n[5/5] Executando registros em paralelo...")
    threads = []
    resultados = [None] * len(open_results)

    def worker(idx, open_res, pid, email, senha):
        res = executar_registro_perfil(open_res, idx + 1, pid, email, senha)
        resultados[idx] = res

    for i, ores in enumerate(open_results):
        pid = profile_ids[i]
        email, senha = credenciais_list[i]
        if email is None:
            continue
        t = threading.Thread(target=worker, args=(i, ores, pid, email, senha))
        threads.append(t)
        t.start()
        time.sleep(2)

    for t in threads:
        t.join()

    # 6) Enviar resumo pro Telegram
    print("\n[6/6] Enviando resumo pro Telegram...")
    mensagens = []
    for r in resultados:
        if r:
            pix_codigo = r["pix"] if r["pix"] != "N/A" else "Não copiado"
            msg = f"""*Perfil {r['perfil_num']} (ixBrowser ID: `{r['profile_id']}`)*
Email: `{r['email']}`
Senha: `{r['senha']}`
PIX: `{pix_codigo}`"""
            mensagens.append(msg)

    if mensagens:
        enviar_telegram_lote(mensagens)
    else:
        print("Nenhum registro bem-sucedido para enviar.")

    print("\n" + "=" * 60)
    print("CONCLUÍDO!")
    print(f"Perfis criados: {len(profile_ids)}")
    print(f"Registros OK: {sum(1 for r in resultados if r)}")
    print("Pressione Ctrl+C para fechar todos os perfis.")
    print("=" * 60)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nFechando todos os perfis...")
        client.close_profile_in_batches(profile_ids)
        print("Perfis fechados.")


if __name__ == "__main__":
    main()
