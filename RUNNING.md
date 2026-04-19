How to run the YouTube Pipeline locally

1) Activate the virtual environment (Windows):

   c:/youtube-pipeline/.venv/Scripts/activate

2) Install dependencies (if needed):

   c:/youtube-pipeline/.venv/Scripts/python.exe -m pip install -r requirements.txt

3) Start the Flask server:

   c:/youtube-pipeline/.venv/Scripts/python.exe app_dynamic.py

4) Open the dashboard in your browser:

   http://localhost:5000

Notes:
- Ensure `config/config.py` has `YOUTUBE_API_KEY` set (it defaults to a key if not set).
- Endpoints tested: `/api/extract` (topic), `/api/extract-playlist`, `/api/extract-channel`, `/api/stats`.
