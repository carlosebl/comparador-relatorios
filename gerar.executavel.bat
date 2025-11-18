@echo off
echo ========================================================
echo   GERADOR DE EXECUTAVEL (V3 - MODO MODULO)
echo ========================================================
echo.

:: 1. Verifica Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado!
    pause
    exit /b
)

echo [1/4] Verificando bibliotecas...
:: Instalamos quietamente para nao poluir a tela
python -m pip install --user pandas numpy pyinstaller

echo.
echo [2/4] Limpando tentativas anteriores...
rmdir /s /q build
rmdir /s /q dist
del /q *.spec

echo.
echo [3/4] Criando o executavel...
echo       (Isso pode demorar uns 2 minutos. Aguarde...)
echo.

:: --- A CORRECAO ESTA AQUI ---
:: Em vez de chamar "pyinstaller", chamamos "python -m PyInstaller"
python -m PyInstaller --noconfirm --onefile --windowed --clean ^
 --collect-all "pandas" ^
 --collect-all "numpy" ^
 --name "Comparador_Relatorios" ^
 Comparador_Relatorios.py

:: Verifica se deu erro
if %errorlevel% neq 0 (
    echo.
    echo [ERRO FATAL] A criacao do executavel falhou.
    echo Tire um print desta tela e me mostre.
    pause
    exit /b
)

echo.
echo [4/4] Limpeza final...
rmdir /s /q build
del /q *.spec

echo.
echo ========================================================
echo                 SUCESSO! 
echo ========================================================
echo O arquivo "Comparador_Relatorio.exe" 
echo ESTA PRONTO dentro da pasta "dist".
echo.
pause