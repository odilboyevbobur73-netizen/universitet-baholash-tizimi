@echo off
echo ====================================
echo   Maktab Baholash Tizimi
echo ====================================
echo.

cd /d "%~dp0"

echo [1/2] Kutubxonalarni o'rnatish...
C:\Users\ASUS\AppData\Local\Programs\Python\Python313\python.exe -m pip install -r requirements.txt -q

echo.
echo [2/2] Server ishga tushmoqda...
echo.
echo   Saytni ochish uchun: http://localhost:8000/ui/index.html
echo   API docs: http://localhost:8000/docs
echo.
echo   Default login: admin / admin123
echo.

cd backend
C:\Users\ASUS\AppData\Local\Programs\Python\Python313\python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
