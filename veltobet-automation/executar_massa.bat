@echo off
chcp 65001 >nul
echo ========================================
echo  ixBrowser - Registro em Massa (8 Perfis)
echo ========================================
echo.

REM Ativar ambiente virtual
call "%~dp0venv_ixbrowser\Scripts\activate.bat"

REM Executar script de 8 perfis em massa
python "%~dp0registro_massa.py"

pause
