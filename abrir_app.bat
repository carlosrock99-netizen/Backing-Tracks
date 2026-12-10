@echo off
chcp 65001 >nul
title BackingTracks Studio - Inicializando...
cd /d "%~dp0"

echo ===================================================
echo   BackingTracks Studio - Verificando ambiente...
echo ===================================================

:: 1. Verifica se o Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado no sistema!
    echo Baixe e instale o Python 3.12 em: https://www.python.org/downloads/
    echo IMPORTANTE: Marque a opcao "Add python.exe to PATH" na instalacao.
    pause
    exit /b 1
)

:: 2. Cria o ambiente virtual (.venv) na primeira execucao
if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Criando ambiente virtual isolado ^(.venv^)...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERRO] Falha ao criar ambiente virtual.
        pause
        exit /b 1
    )
)

:: 3. Instala ou verifica dependencias (incluindo FFmpeg embutido)
if not exist ".venv\.deps_ok" (
    echo [2/3] Instalando dependencias ^(FastAPI, Demucs, yt-dlp, FFmpeg^)...
    echo Isso acontece apenas na primeira vez e pode levar alguns minutos.
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERRO] Falha ao instalar dependencias. Verifique sua conexao com a internet.
        pause
        exit /b 1
    )
    echo ok > ".venv\.deps_ok"
)

:: 4. Inicia o aplicativo usando o Python do .venv (sem janela preta apos abrir)
echo [3/3] Abrindo BackingTracks Studio...
start "" ".venv\Scripts\pythonw.exe" app_mixer.py
exit
