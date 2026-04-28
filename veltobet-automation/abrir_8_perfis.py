#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para criar 8 perfis no ixBrowser, abrir todos simultaneamente
e organizar em tiles (4 em cima, 4 embaixo).
"""

import sys
import time

from ixbrowser_local_api import IXBrowserClient
from ixbrowser_local_api import Profile, Preference, Fingerprint, Proxy, Consts

# URL alvo
TARGET_URL = "https://www.veltobet.com/s/?agentid=11600257"

# Proxy settings
PROXY_HOST = "global.rotgb.711proxy.com"
PROXY_PORT = "10000"
PROXY_USER = "USER572919-zone-custom-region-BR"
PROXY_PASS = "7c14f7"


def criar_perfil(client, nome):
    """Cria um perfil."""
    p = Profile()
    p.random_color()
    p.name = nome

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

    result = client.create_profile(p)
    if result is None:
        print(f"Erro ao criar perfil {nome}:", client.message)
        return None
    if isinstance(result, dict):
        return result.get("profile_id")
    return result


def main():
    print("=" * 60)
    print("ixBrowser - Criar e Abrir 8 Perfis em Tiles")
    print("=" * 60)

    client = IXBrowserClient()
    client.show_request_log = True

    # 1) Criar 8 perfis
    print("\nCriando 8 perfis...")
    profile_ids = []
    for i in range(1, 9):
        nome = f"Veltobet {i:02d} " + time.strftime("%H:%M:%S")
        pid = criar_perfil(client, nome)
        if pid:
            profile_ids.append(pid)
            print(f"Perfil {i}/8 criado: ID={pid}")
        else:
            print(f"Falha ao criar perfil {i}")
        time.sleep(0.5)

    if len(profile_ids) == 0:
        print("Nenhum perfil criado. Encerrando.")
        sys.exit(1)

    print(f"\nTotal de perfis criados: {len(profile_ids)}")
    print("IDs:", profile_ids)

    # 2) Abrir todos os perfis
    print("\nAbrindo perfis...")
    for pid in profile_ids:
        result = client.open_profile(pid, cookies_backup=False, load_profile_info_page=False)
        if result:
            print(f"Perfil {pid} aberto.")
        else:
            print(f"Erro ao abrir perfil {pid}:", client.message)
        time.sleep(1)

    # 3) Aguardar janelas abrirem
    print("\nAguardando 5 segundos para janelas carregarem...")
    time.sleep(5)

    # 4) Organizar em tiles (4 por linha = 4 cima, 4 baixo)
    print("\nOrganizando janelas em tiles (4x2)...")
    result = client.arrange_tile_opened_profile(
        per_line_number_of_profiles=4,
        layout=1,
        adaptive=1
    )
    if result:
        print("Janelas organizadas com sucesso!")
    else:
        print("Erro ao organizar janelas:", client.message)

    print("\n" + "=" * 60)
    print("Pronto! 8 perfis abertos e organizados.")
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
