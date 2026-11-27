@echo off
title Sistema de Gestion de Biblioteca
echo Iniciando Sistema de Biblioteca...
cd /d "%~dp0"
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe main.py
) else (
    python main.py
)
pause
