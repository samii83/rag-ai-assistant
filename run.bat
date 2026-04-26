@echo off
title RAG Local - Starting Servers...

echo.
echo ============================================
echo RAG Local - Document Q&A System
echo ============================================
echo.
echo Starting FastAPI Backend on port 8000...
start "RAG Local - Backend" cmd /k "uvicorn app:app --reload"

timeout /t 3

echo Starting Frontend Server on port 8001...
start "RAG Local - Frontend" cmd /k "python -m http.server 8001"

timeout /t 2

echo.
echo ============================================
echo Servers starting...
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8001
echo Docs:     http://localhost:8000/docs
echo.
echo Opening frontend in browser...
timeout /t 2

start http://localhost:8001

echo.
echo ============================================
echo Servers are running! Check the terminal windows.
echo Close terminal windows to stop the servers.
echo ============================================
echo.
