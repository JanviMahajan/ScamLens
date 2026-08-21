# ScamLens

ScamLens is a beginner-friendly Django MVP that turns suspicious messages, screenshots and URLs into cautious, explainable risk guidance. It runs immediately in deterministic Demo Analysis Mode, and optionally uses Gemini for multimodal analysis.

## Live Demo

[Open ScamLens on Render](https://scamlens-28ap.onrender.com/)

## Run on a Mac

From this folder:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    cp .env.example .env
    python manage.py migrate
    python manage.py runserver

Open http://127.0.0.1:8000/. Stop the server with Control-C.

The app works without an API key. To enable Gemini, edit .env, add GEMINI_API_KEY=your_real_key_here, and restart the server. Never commit .env; it is ignored by Git.

## Deploy on Render

The included Render Blueprint creates the web service with SQLite for a zero-cost demo deployment. Connect the repository in Render and choose Blueprint deployment, then provide GEMINI_API_KEY when prompted.

Manual Render commands:

    Build command: ./build.sh
    Start command: gunicorn scamlens.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --timeout 120

Set DEBUG=False, generate a strong SECRET_KEY, and optionally set GEMINI_API_KEY. Render automatically supplies RENDER_EXTERNAL_HOSTNAME. If DATABASE_URL is omitted, ScamLens uses SQLite. Render's free filesystem is ephemeral, so SQLite reports and sessions can be reset after restarts or redeployments. The Django project module is scamlens and its WSGI application is scamlens.wsgi:application.

## Features

- Responsive Bootstrap 5 landing, analysis, report and private history pages
- Message, image and URL inputs with backend and frontend validation
- JPG/JPEG, PNG and WEBP preview and 5 MB limit
- Deterministic demo detection for payments, credentials, urgency, unrealistic earnings, guaranteed returns, crypto and shortened links
- Safe URL inspection: only HTTP(S), hostname-only storage, no crawling or link visits
- Optional Gemini multimodal analysis with JSON mode, timeout, strict normalisation and safe fallback
- Explainable evidence, responses, actions, verification questions and limitations
- UUID reports protected by anonymous Django session ownership
- Screenshot bytes are processed in memory and never stored
- Feedback, history clearing, copy and print-friendly reports
- Dark mode persisted in localStorage

## Development commands

    source .venv/bin/activate
    python manage.py check
    python manage.py test
    python manage.py makemigrations --check

## Privacy and limitations

ScamLens provides risk guidance and cannot guarantee whether something is legitimate. Users should not upload passwords, OTPs, payment-card details, banking information or sensitive identity documents. Screenshots are not saved.

## Future improvements

Potential follow-ups—deliberately outside this MVP—include Google Safe Browsing, VirusTotal, multilingual analysis, live company verification and LangGraph-based agent workflows.
