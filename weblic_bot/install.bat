@echo off
echo ========================================
echo WebLic Bot - Script de Instalacao
echo ========================================
echo.

:: Verifica se Python esta instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado!
    echo Por favor, instale o Python 3.8+ de https://python.org
    pause
    exit /b 1
)

echo Python encontrado: 
python --version
echo.

:: Cria ambiente virtual
echo Criando ambiente virtual...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERRO: Falha ao criar ambiente virtual
    pause
    exit /b 1
)

:: Ativa ambiente virtual
echo Ativando ambiente virtual...
call venv\Scripts\activate.bat

:: Atualiza pip
echo Atualizando pip...
python -m pip install --upgrade pip

:: Instala dependencias
echo Instalando dependencias...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERRO: Falha ao instalar dependencias
    pause
    exit /b 1
)

:: Instala Playwright browsers
echo Instalando navegadores do Playwright...
playwright install
if %errorlevel% neq 0 (
    echo AVISO: Falha ao instalar navegadores do Playwright
    echo O programa pode nao funcionar corretamente
)

:: Cria diretorios necessarios
echo Criando diretorios...
if not exist "logs" mkdir logs
if not exist "assets" mkdir assets
if not exist "assets\sounds" mkdir assets\sounds

:: Cria arquivo de inicializacao
echo Criando script de inicializacao...
echo @echo off > start_weblic_bot.bat
echo call venv\Scripts\activate.bat >> start_weblic_bot.bat
echo python main.py >> start_weblic_bot.bat
echo pause >> start_weblic_bot.bat

echo.
echo ========================================
echo INSTALACAO CONCLUIDA COM SUCESSO!
echo ========================================
echo.
echo Para iniciar o WebLic Bot:
echo 1. Execute o arquivo "start_weblic_bot.bat"
echo 2. Ou abra o prompt de comando nesta pasta e digite:
echo    venv\Scripts\activate.bat
echo    python main.py
echo.
echo Arquivos criados:
echo - venv\               (ambiente virtual Python)
echo - logs\               (logs do sistema)
echo - assets\sounds\      (arquivos de som - opcional)
echo - start_weblic_bot.bat (script de inicializacao)
echo.
pause