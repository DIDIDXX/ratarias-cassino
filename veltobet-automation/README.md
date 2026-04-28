# Veltobet Automation

Scripts para automação de registro em massa no ixBrowser + Veltobet.

## Scripts

- **`criar_perfil_e_abrir.py`** — Cria 1 perfil no ixBrowser, registra no Veltobet e envia dados pro Telegram.
- **`abrir_8_perfis.py`** — Cria e abre 8 perfis simultâneos organizados em tiles (4x2).
- **`registro_massa.py`** — Cria 8 perfis, abre em tiles e executa registro automático em paralelo em todos.

## Atalhos

- **`executar.bat`** — Roda o script de 1 perfil.
- **`executar_massa.bat`** — Roda o script de 8 perfis em massa.

## Requisitos

- ixBrowser instalado e rodando
- Python 3.12+
- Dependências: `ixbrowser-local-api`, `selenium`, `requests`, `pyperclip`

## Instalação

```bash
python -m venv venv_ixbrowser
.\venv_ixbrowser\Scripts\pip install ixbrowser-local-api selenium requests pyperclip
```

## Configuração

Edite os scripts e ajuste:
- Proxy (se necessário)
- Token do bot do Telegram
- Username do Telegram
- XPaths (se o site mudar)

## Aviso

Este projeto é para fins educacionais. Use por sua conta e risco.
