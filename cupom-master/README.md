# Cupom Master

Ferramenta para aplicar cupons simultaneamente em múltiplas contas do site [Aposta1](https://app.aposta1.bet.br/), ideal para lives onde os cupons saem rápido.

## Funcionalidades

- **Painel de controle** sempre-no-topo para você não perder de vista durante a live
- **Cola o cupom** em todas as contas em menos de 1 segundo
- **Suporte para Windows e Mac**
- **Perfis separados** — cada conta mantém login/cookies independentes
- **Detecção automática** de janelas do Chrome abertas

## Estrutura

```
cupom-master/
├── windows/           # Scripts para Windows
│   ├── cupom_master.py
│   ├── abrir_4_abas.py
│   ├── abrir_4_abas.bat
│   └── iniciar_cupom_master.bat
└── mac/               # Scripts para macOS
    ├── cupom_master_mac.py
    └── iniciar_mac.command
```

## Windows

### Pré-requisitos

- Python 3.8+
- Google Chrome instalado
- Bibliotecas Python:
  ```bash
  pip install selenium pyautogui pyperclip pywin32
  ```

### Como usar

1. **Abrir os navegadores**
   - Dê 2 cliques em `abrir_4_abas.bat`
   - Vai abrir 4 janelas do Chrome lado a lado

2. **Fazer login**
   - Entre com uma conta diferente em cada janela
   - Os logins ficam salvos automaticamente

3. **Deixar o cursor no campo do cupom**
   - Clique no campo de código promocional em cada uma das 4 janelas

4. **Abrir o painel**
   - Dê 2 cliques em `iniciar_cupom_master.bat`

5. **Detectar janelas**
   - No painel, clique em **"Detectar Janelas Abertas"**

6. **Aplicar o cupom**
   - Digite o cupom e aperte **ENTER**
   - Pronto! Vai para todas as contas instantaneamente!

## Mac

### Pré-requisitos

- Python 3.8+
- Google Chrome instalado
- Bibliotecas Python:
  ```bash
  pip3 install pyautogui pyperclip
  ```

### Permissões

O `pyautogui` precisa de acesso de Acessibilidade no macOS:

**Preferências do Sistema** → **Segurança e Privacidade** → **Acessibilidade** → Adicione o **Terminal** (marque a caixinha)

### Como usar

1. **Rodar o script**
   ```bash
   python3 cupom-master/mac/cupom_master_mac.py
   ```
   Ou dê 2 cliques em `iniciar_mac.command` (botão direito → Abrir)

2. **Detectar janelas**
   - Abra o Chrome com as contas logadas
   - No painel, clique em **"Detectar Janelas"**

3. **Aplicar o cupom**
   - Digite o cupom e aperte **ENTER**

## Dicas

- Deixe o **cursor piscando no campo do cupom** em todas as janelas antes de clicar em "Aplicar"
- O painel fica **sempre no topo** da tela, por cima da live
- Use o botão **"COLAR"** se copiou o cupom direto da live

## Aviso

Use por sua conta e risco. O objetivo é facilitar a aplicação de cupons legítimos em contas que você possui.
