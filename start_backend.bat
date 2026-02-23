@echo off
echo Starting VidaRacoes Backend...
call venv\Scripts\activate
pip install -r requirements.txt
python run.py
pause
