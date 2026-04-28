#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para criar perfil no ixBrowser, registrar no Veltobet
e enviar dados para Telegram.
"""

import sys
import time
import random
import string
import requests
import pyperclip

from ixbrowser_local_api import IXBrowserClient
from ixbrowser_local_api import Profile, Preference, Fingerprint, Proxy, Consts
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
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

# XPaths pós-registro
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
TELEGRAM_USERNAME = "didixxcrypto"  # sem o @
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


def resolve_chat_id():
    """Tenta obter chat_id a partir do username via getUpdates."""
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
                        print(f"Chat ID resolvido para @{TELEGRAM_USERNAME}: {TELEGRAM_CHAT_ID}")
                        return TELEGRAM_CHAT_ID
        print(f"AVISO: Não encontrei mensagens de @{TELEGRAM_USERNAME}. Manda uma mensagem pro bot primeiro!")
    except Exception as e:
        print("Erro ao resolver chat_id:", e)
    return None


def enviar_telegram(texto, codigo_pix=None):
    """Envia mensagem para o bot do Telegram."""
    chat_id = resolve_chat_id()
    if not chat_id:
        print("Não foi possível enviar Telegram: chat_id não resolvido.")
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        # Se tiver código PIX, envia em bloco de código copiável
        if codigo_pix:
            mensagem = f"{texto}\n\n`{codigo_pix}`"
        else:
            mensagem = texto
        payload = {
            "chat_id": chat_id,
            "text": mensagem,
            "parse_mode": "Markdown"
        }
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code == 200:
            print("Mensagem enviada ao Telegram.")
        else:
            print("Falha ao enviar Telegram:", r.text)
    except Exception as e:
        print("Erro ao enviar Telegram:", e)


def gerar_credenciais():
    """Gera email e senha aleatórios."""
    nome = random.choice(NOMES)
    numero = str(random.randint(1, 999)).zfill(3)
    email = f"{nome}{numero}@gmail.com"
    senha = f"{nome}123"
    return email, senha, nome


def js_click(driver, element):
    """Clica via JavaScript."""
    driver.execute_script("arguments[0].click();", element)


def esperar_e_clicar(driver, xpath, timeout=15):
    """Espera elemento e clica (com fallback JS)."""
    wait = WebDriverWait(driver, timeout)
    el = wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    try:
        el.click()
    except Exception:
        js_click(driver, el)
    return el


def criar_perfil():
    """Cria um novo perfil no ixBrowser."""
    c = IXBrowserClient()
    c.show_request_log = True

    # Gera email antes para salvar na note do perfil
    email, senha, _ = gerar_credenciais()

    p = Profile()
    p.random_color()
    p.name = "Veltobet " + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time()))
    p.note = email  # marcação com o email usado

    proxy = Proxy()
    proxy.change_to_custom_mode(
        Consts.PROXY_TYPE_HTTP,
        PROXY_HOST,
        PROXY_PORT,
        proxy_user=PROXY_USER,
        proxy_password=PROXY_PASS
    )
    p.proxy_config = proxy

    preference = Preference()
    preference.open_url = TARGET_URL
    preference.load_profile_info_page = 0
    p.preference_config = preference

    fingerprint = Fingerprint()
    fingerprint.language_type = 2
    fingerprint.language = 'pt'
    p.fingerprint_config = fingerprint

    result = c.create_profile(p)
    if result is None:
        print("Erro ao criar perfil:", c.message)
        return None, None, None, c

    print("Perfil criado com sucesso:", result)
    if isinstance(result, dict):
        profile_id = result.get("profile_id")
    else:
        profile_id = result
    return profile_id, email, senha, c


def abrir_perfil(profile_id, client):
    """Abre o perfil criado."""
    open_result = client.open_profile(
        profile_id,
        cookies_backup=False,
        load_profile_info_page=False
    )
    if open_result is None:
        print("Erro ao abrir perfil:", client.message)
        return None
    print("Perfil aberto com sucesso:", open_result)
    return open_result


def conectar_selenium(open_result):
    """Conecta ao perfil aberto."""
    web_driver_path = open_result["webdriver"]
    debugging_address = open_result["debugging_address"]
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", debugging_address)
    driver = Chrome(service=Service(web_driver_path), options=chrome_options)
    print("Selenium conectado.")
    return driver


def tentar_clique_multiplo(driver, xpaths, timeout=10):
    """Tenta clicar no primeiro XPath disponível."""
    for xpath in xpaths:
        try:
            print(f"Tentando clicar: {xpath}")
            esperar_e_clicar(driver, xpath, timeout=timeout)
            return True
        except Exception:
            continue
    return False


def fazer_registro(driver, profile_id, email, senha):
    """Executa todo o fluxo de registro e captura."""
    print(f"Credenciais: {email} / {senha}")

    # 1) Fechar diálogo
    print("Fechando diálogo...")
    try:
        js_click(driver, WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, XPATH_FECHAR_DIALOG))
        ))
        time.sleep(1.5)
    except Exception:
        print("Sem diálogo.")

    # 2) Clicar Registrar
    print("Clicando em Registrar...")
    esperar_e_clicar(driver, XPATH_REGISTRAR)
    time.sleep(2)

    # 3) Preencher formulário
    try:
        campo_email = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@type='email']"))
        )
        campo_email.clear()
        campo_email.send_keys(email)
        time.sleep(0.5)

        campo_senha = driver.find_element(By.XPATH, "//input[@type='password']")
        campo_senha.clear()
        campo_senha.send_keys(senha)
        time.sleep(0.5)
    except Exception as e:
        print("Aviso preenchimento:", e)

    # 4) Checkboxes
    print("Marcando checkboxes...")
    for xp in [XPATH_CHECKBOX_1, XPATH_CHECKBOX_2]:
        try:
            esperar_e_clicar(driver, xp, timeout=5)
            time.sleep(0.5)
        except Exception:
            pass
    time.sleep(1)
    driver.save_screenshot("apos_checkboxes.png")

    # 5) Clicar Cadastre-se
    print("Aguardando 15 segundos antes de clicar em Cadastre-se...")
    time.sleep(15)
    print("Clicando em Cadastre-se...")

    driver.save_screenshot("antes_cadastrese.png")

    # Encontra o botão
    clicou = False
    try:
        print("  Procurando botão Cadastre-se...")
        span = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, XPATH_BTN_CADASTRAR))
        )
        botao = span.find_element(By.XPATH, "..")
        print(f"  Botão encontrado: tag={botao.tag_name}, disabled={botao.get_attribute('disabled')}, classes={botao.get_attribute('class')}")
        
        # Scroll até o botão
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao)
        time.sleep(0.5)
        
        # Se o botão estiver disabled, tenta habilitar via JS
        is_disabled = botao.get_attribute("disabled")
        if is_disabled:
            print("  Botão está DISABLED! Tentando habilitar via JS...")
            driver.execute_script("arguments[0].removeAttribute('disabled');", botao)
            driver.execute_script("arguments[0].classList.remove('v-btn--disabled');", botao)
            time.sleep(0.5)
        
        # Clica via JS (mais confiável)
        driver.execute_script("arguments[0].click();", botao)
        clicou = True
        print("  Clicado com JavaScript!")
    except Exception as e:
        print(f"  Falhou: {e}")

    if not clicou:
        print("ERRO: Não conseguiu clicar em Cadastre-se!")
        driver.save_screenshot("erro_cadastrese.png")
        return False

    print("Cadastre-se clicado!")
    time.sleep(6)  # aguarda transição de página

    # 6) Clicar botão do header pós-registro
    print("Clicando botão do header...")
    try:
        esperar_e_clicar(driver, XPATH_HEADER_BTN, timeout=10)
        time.sleep(2)
    except Exception as e:
        print("Header btn erro (continuando):", e)
        driver.save_screenshot("erro_header.png")

    time.sleep(3)

    # 7) Digitar número aleatório 20-29
    print("Digitando número...")
    try:
        campo_num = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, XPATH_INPUT_NUMERO))
        )
        numero = str(random.randint(20, 29))
        campo_num.clear()
        campo_num.send_keys(numero)
        print(f"Número digitado: {numero}")
        time.sleep(1)
    except Exception as e:
        print("Erro input número:", e)
        driver.save_screenshot("erro_input_numero.png")

    # 8) Clicar confirmar
    print("Clicando confirmar...")
    try:
        esperar_e_clicar(driver, XPATH_BTN_CONFIRMAR, timeout=10)
        time.sleep(2)
    except Exception as e:
        print("Erro confirmar:", e)
        driver.save_screenshot("erro_confirmar.png")

    # 9) Clicar botão final
    print("Clicando botão final...")
    try:
        esperar_e_clicar(driver, XPATH_BTN_FINAL, timeout=10)
        time.sleep(2)
    except Exception as e:
        print("Erro botão final:", e)
        driver.save_screenshot("erro_botao_final.png")

    time.sleep(3)

    # 10) Tentar copiar texto (clica no botão copiar e lê clipboard)
    print("Tentando copiar texto...")
    texto_copiado = None
    try:
        botoes_copiar = driver.find_elements(By.XPATH, "//button[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'copiar')]")
        if not botoes_copiar:
            botoes_copiar = driver.find_elements(By.XPATH, "//button[contains(@class, 'copy') or contains(@title, 'copiar')]")
        if botoes_copiar:
            js_click(driver, botoes_copiar[0])
            time.sleep(1)
            texto_copiado = pyperclip.paste()
            print("Texto copiado:", texto_copiado)
        else:
            inputs = driver.find_elements(By.XPATH, "//input[@type='text' and @readonly]")
            if inputs:
                texto_copiado = inputs[0].get_attribute("value")
                print("Texto lido do input:", texto_copiado)
        driver.save_screenshot("tela_final.png")
    except Exception as e:
        print("Erro ao copiar:", e)
        driver.save_screenshot("erro_copiar.png")

    # 11) Enviar para Telegram (inclui profile_id do ixBrowser)
    msg = f"""Novo Registro Veltobet (Perfil ixBrowser ID: `{profile_id}`)
Email: {email}
Senha: {senha}"""
    enviar_telegram(msg, codigo_pix=texto_copiado)
    return True


def main():
    print("=" * 60)
    print("ixBrowser - Veltobet Auto Registro")
    print("=" * 60)

    profile_id, email, senha, client = criar_perfil()
    if profile_id is None:
        sys.exit(1)

    open_result = abrir_perfil(profile_id, client)
    if open_result is None:
        sys.exit(1)

    try:
        driver = conectar_selenium(open_result)
        time.sleep(5)
        sucesso = fazer_registro(driver, profile_id, email, senha)
        if not sucesso:
            print("\nFalha ao clicar em Cadastre-se. Fechando perfil...")
            sys.exit(1)

        print("\nPressione Ctrl+C para fechar o perfil e encerrar.")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nEncerrando...")
    finally:
        client.close_profile(profile_id)
        print("Perfil fechado.")


if __name__ == "__main__":
    main()
