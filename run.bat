@echo off
echo [INFO] Setting up virtual environment...
python -m venv venv

echo [INFO] Activating virtual environment...
call venv\Scripts\activate

echo [INFO] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo [INFO] Launching Streamlit app...
streamlit run collaborative_ui.py

pause
