#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mac: Cria perfil no Chrome, registra no Veltobet e envia dados pro Telegram.
Sem ixBrowser - usa Chrome puro com proxy via argumentos.
"""

import os
import random
import string
import time
import requests
import pyperclip

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# CONFIGURAÇÕES
# ==========================================
TARGET_URL = "https://www.veltobet.com/s/?agentid=11600257"

# Proxy
PROXY_HOST = "global.rotgb.711proxy.com"
PROXY_PORT = "10000"
PROXY_USER = "USER572919-zone-custom-region-BR"
PROXY_PASS = "7c14f7"
PROXY_URL = f"http://{PROXY_USER}:{PROXY_PASS}@{PROXY_HOST}:{PROXY_PORT}"

# XPaths (iguais ao Windows)
XPATH_FECHAR_DIALOG = "/html/body/div[2]/div/div[2]/div/div[2]/div[3]"
XPATH_REGISTRAR = "/html/body/div[1]/div/div/div/div/div[1]/header/div/div[2]/button[2]"
XPATH_CHECKBOX_1 = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/div[4]/div[1]/div"
XPATH_CHECKBOX_2 = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/div[4]/div[2]/div"
XPATH_BTN_CADASTRAR = "/html/body/div[1]/div/div/div/div/main/div/div/div/div/div[2]/button/span[3]"
XPATH_HEADER_BTN = "/html/body/div[1]/div/div/div/div/div[1]/header/div/div[2]/div/div[1]/div[2]/button"
XPATH_INPUT_NUMERO = "/html/body/div[1]/div/div/div/div/main/div/div/div/div[2]/div[3]/div/div/div[4]/input"
XPATH_BTN_CONFIRMAR = "/html/body/div[1]/div/div/div/div/main/div/div/div/div[2]/div[8]/button"
XPATH_BTN_FINAL = "/html/body/div/div/div[2]/div[2]/button"

# Telegram
TELEGRAM_BOT_TOKEN = "8755403963:AAFpHHVXMujliJmmzDKK44ZMT4fN4l4haS8"
TELEGRAM_USERNAME = "didixxcrypto"
TELEGRAM_CHAT_ID = None

# Nomes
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
                        print(f"Chat ID resolvido: {TELEGRAM_CHAT_ID}")
                        return TELEGRAM_CHAT_ID
        print(f"AVISO: Manda uma mensagem pro bot primeiro!")
    except Exception as e:
        print("Erro ao resolver chat_id:", e)
    return None


def enviar_telegram(texto, codigo_pix=None):
    chat_id = resolve_chat_id()
    if not chat_id:
        print("Não foi possível enviar Telegram.")
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        mensagem = f"{texto}\n\n`{codigo_pix}`" if codigo_pix else texto
        payload = {"chat_id": chat_id, "text": mensagem, "parse_mode": "Markdown"}
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code == 200:
            print("Mensagem enviada ao Telegram.")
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


def criar_driver(profile_index=0):
    """Cria um driver Chrome no Mac com perfil separado e proxy."""
    profile_dir = os.path.join(
        os.path.dirname(__file__),
        f"chrome_profiles_mac/registro_{profile_index}"
    )
    os.makedirs(profile_dir, exist_ok=True)

    chrome_options = Options()
    chrome_options.add_argument(f"--user-data-dir={profile_dir}")
    chrome_options.add_argument(f"--proxy-server={PROXY_URL}")
    chrome_options.add_argument("--no-first-run")
    chrome_options.add_argument("--no-default-browser-check")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=chrome_options)
    driver.get(TARGET_URL)
    return driver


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


def fazer_registro(driver, email, senha):
    print(f"Credenciais: {email} / {senha}")

    # Fechar diálogo
    try:
        js_click(driver, WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, XPATH_FECHAR_DIALOG))
        ))
        time.sleep(1.5)
    except Exception:
        pass

    # Registrar
    esperar_e_clicar(driver, XPATH_REGISTRAR)
    time.sleep(2)

    # Preencher
    try:
        campo_email = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@type='email']"))
        )
        campo_email.clear()
        campo_email.send_keys(email)
        campo_senha = driver.find_element(By.XPATH, "//input[@type='password']")
        campo_senha.clear()
        campo_senha.send_keys(senha)
    except Exception as e:
        print("Aviso preenchimento:", e)

    # Checkboxes
    for xp in [XPATH_CHECKBOX_1, XPATH_CHECKBOX_2]:
        try:
            esperar_e_clicar(driver, xp, timeout=5)
            time.sleep(0.5)
        except Exception:
            pass
    time.sleep(1)

    # Cadastre-se
    time.sleep(15)
    try:
        span = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, XPATH_BTN_CADASTRAR))
        )
        botao = span.find_element(By.XPATH, "..")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao)
        time.sleep(0.5)
        if botao.get_attribute("disabled"):
            driver.execute_script("arguments[0].removeAttribute('disabled');", botao)
            driver.execute_script("arguments[0].classList.remove('v-btn--disabled');", botao)
            time.sleep(0.5)
        driver.execute_script("arguments[0].click();", botao)
    except Exception as e:
        print(f"Erro ao clicar Cadastre-se: {e}")
        return False

    print("Cadastre-se clicado!")
    time.sleep(6)

    # Header
    try:
        esperar_e_clicar(driver, XPATH_HEADER_BTN, timeout=10)
        time.sleep(2)
    except Exception:
        pass
    time.sleep(3)

    # Número
    try:
        campo_num = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, XPATH_INPUT_NUMERO))
        )
        numero = str(random.randint(20, 29))
        campo_num.clear()
        campo_num.send_keys(numero)
        print(f"Número digitado: {numero}")
    except Exception as e:
        print("Erro input número:", e)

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

    msg = f"""Novo Registro Veltobet (Mac)
Email: {email}
Senha: {senha}"""
    enviar_telegram(msg, codigo_pix=texto_copiado)
    return True


def main():
    print("=" * 60)
    print("Veltobet Mac - Auto Registro")
    print("=" * 60)

    email, senha, _ = gerar_credenciais()
    driver = criar_driver(profile_index=0)
    time.sleep(5)

    try:
        sucesso = fazer_registro(driver, email, senha)
        if not sucesso:
            print("Falha no registro.")
    except Exception as e:
        print(f"Erro: {e}")
    finally:
        print("\nPressione Ctrl+C para fechar ou feche manualmente.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            driver.quit()
            print("Fechado.")


if __name__ == "__main__":
    main()
