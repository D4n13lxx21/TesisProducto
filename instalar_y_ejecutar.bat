@echo off
title 🚀 Instalador y Ejecutor - Sistema de Inventario
color 0C

echo =======================================================
echo     🚀 MEGANEGOCIOS INNOVA - SISTEMA DE INVENTARIO
echo =======================================================
echo.

:: Ir al directorio del script
cd /d %~dp0

:: Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no está instalado o no está en el PATH.
    echo Por favor instala Python 3.10 o superior antes de continuar.
    pause
    exit /b
)

:: Crear entorno virtual si no existe
if not exist "venv\" (
    echo 🔧 Creando entorno virtual...
    python -m venv venv
)

:: Activar entorno virtual
echo 🔌 Activando entorno virtual...
call venv\Scripts\activate

:: Actualizar pip
echo ⬆️ Actualizando pip...
python -m pip install --upgrade pip >nul 2>&1

:: Instalar dependencias desde requirements.txt
if exist requirements.txt (
    echo 📦 Instalando dependencias necesarias...
    pip install -r requirements.txt
) else (
    echo ⚠️ No se encontró el archivo requirements.txt. Se instalarán dependencias básicas...
    pip install flask flask_sqlalchemy flask_login pymysql pandas openpyxl fpdf
)

:: Iniciar la aplicación Flask
echo ▶️ Iniciando el sistema...
start http://127.0.0.1:5000
python app.py

pause
