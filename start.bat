@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Tuhib - Phan loai giong nho kho

where node >nul 2>&1
if errorlevel 1 (
    echo [Loi] Khong tim thay Node.js trong PATH. Vui long cai dat Node.js ^>= 22.12.0.
    pause
    exit /b 1
)

where npm >nul 2>&1
if errorlevel 1 (
    echo [Loi] Khong tim thay npm trong PATH. Vui long cai dat Node.js kem npm.
    pause
    exit /b 1
)

if not exist "node_modules" (
    echo [Tuhib] Chua thay node_modules. Dang cai dat thu vien...
    call npm install
    if errorlevel 1 (
        echo [Loi] Cai dat thu vien that bai ^(ma loi %errorlevel%^).
        pause
        exit /b %errorlevel%
    )
)

if not exist "frontend\dist\index.html" (
    echo [Tuhib] Chua thay ban build giao dien. Dang chay npm run build...
    call npm run build
    if errorlevel 1 (
        echo [Loi] Build giao dien that bai ^(ma loi %errorlevel%^).
        pause
        exit /b %errorlevel%
    )
)

node scripts\launch.mjs
set "EXIT_CODE=%errorlevel%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [Loi] May chu Tuhib dung voi ma loi %EXIT_CODE%.
    pause
    exit /b %EXIT_CODE%
)

endlocal
