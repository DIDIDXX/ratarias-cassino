@echo off
chcp 65001 >nul
echo ========================================
echo  ixBrowser - Criar Perfil e Abrir Veltobet
echo ========================================
echo.

REM Ativar ambiente virtual
call "%~dp0venv_ixbrowser\Scripts\activate.bat"

REM Executar script python "%~dp0criar_perfil_e_abrir.py"
python "%~dp0criar_perfil_e_abrir.py"

pause
