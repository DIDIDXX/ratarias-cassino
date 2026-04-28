# Veltobet Automation

Scripts para automação de registro em massa no Veltobet.

## Estrutura

```
veltobet-automation/
├── windows/                  # Scripts para Windows (ixBrowser)
│   ├── criar_perfil_e_abrir.py
│   ├── abrir_8_perfis.py
│   ├── registro_massa.py
│   ├── executar.bat
│   └── executar_massa.bat
└── mac/                      # Scripts para Mac (Chrome puro)
    ├── criar_perfil_e_abrir_mac.py
    ├── abrir_8_perfis_mac.py
    ├── registro_massa_mac.py
    ├── criar_perfil.command
    ├── abrir_8_perfis.command
    └── registro_massa.command
```

---

## Windows

Usa **ixBrowser** (antidetect browser) para criar perfis com fingerprint único.

### Scripts

- **`criar_perfil_e_abrir.py`** — Cria 1 perfil no ixBrowser, registra no Veltobet e envia dados pro Telegram.
- **`abrir_8_perfis.py`** — Cria e abre 8 perfis simultâneos organizados em tiles (4x2).
- **`registro_massa.py`** — Cria 8 perfis, abre em tiles e executa registro automático em paralelo em todos.

### Atalhos

- **`executar.bat`** — Roda o script de 1 perfil.
- **`executar_massa.bat`** — Roda o script de 8 perfis em massa.

### Requisitos

- ixBrowser instalado e rodando
- Python 3.12+
- Dependências:
  ```bash
  pip install ixbrowser-local-api selenium requests pyperclip
  ```

---

## Mac

Usa **Chrome puro** com perfis separados (`--user-data-dir`) e proxy via argumentos `--proxy-server`.

> O ixBrowser **não tem versão para Mac**, então usamos Chrome com perfis isolados + proxy manual.

### Scripts

- **`criar_perfil_e_abrir_mac.py`** — Abre Chrome com proxy, registra 1 conta no Veltobet e envia pro Telegram.
- **`abrir_8_perfis_mac.py`** — Abre 8 janelas do Chrome com perfis separados e proxy, organizadas em tiles via AppleScript.
- **`registro_massa_mac.py`** — Abre 8 perfis e executa registro automático em paralelo.

### Atalhos

- **`criar_perfil.command`** — Roda o script de 1 perfil.
- **`abrir_8_perfis.command`** — Roda o script de 8 perfis.
- **`registro_massa.command`** — Roda o script de registro em massa.

### Requisitos

- Google Chrome instalado
- Python 3.8+
- Dependências:
  ```bash
  pip3 install selenium requests pyperclip
  ```

### Permissões no Mac

O Selenium precisa de permissão para controlar o Chrome:

1. **Preferências do Sistema** → **Segurança e Privacidade** → **Acessibilidade**
2. Clique no cadeado e digite sua senha
3. Adicione o **Terminal** (ou o app que você usa pra rodar os scripts)
4. Marque a caixinha ao lado

---

## Configuração

Edite os scripts e ajuste:
- Proxy (se necessário)
- Token do bot do Telegram
- Username do Telegram
- XPaths (se o site mudar)

## Aviso

Este projeto é para fins educacionais. Use por sua conta e risco.
