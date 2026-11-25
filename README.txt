SMART LEARN AI - FULL PROJECT STARTER

FEATURES
- Vibrant responsive dashboard
- Offline AI Teacher demo knowledge base
- MCQ quiz with four options, scoring and explanations
- Mock viva examiner with basic keyword scoring
- Subject manager and weekly timetable (add/delete slots)
- Student attendance and teacher attendance register
- Attendance filters and quiz/viva reports
- SQLite database created automatically

WINDOWS INSTALLATION
1. Install Python from https://www.python.org/downloads/windows/
   During setup tick "Add python.exe to PATH".
2. Extract this ZIP and open the Smart_Learn_AI_Full_Project folder in VS Code.
3. Open VS Code PowerShell terminal and run each command:

   py --version
   py -m venv .venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python app.py

4. Open http://127.0.0.1:5000

If 'py' is not recognised, reinstall Python with PATH enabled, then restart VS Code.

IMPORTANT
- Local development app; database file smart_learn.db is created automatically.
- AI Teacher is an offline sample knowledge base, not generative AI.
- Viva uses keyword matching, not semantic AI grading.
- Attendance is manually entered, not biometric/GPS.
- Add your own syllabus questions to QUIZ in app.py.
- For real AI chat, PDF teaching, voice viva and semantic evaluation, integrate a local LLM or AI API.
- Change the Flask secret key and disable debug mode before any public deployment.
