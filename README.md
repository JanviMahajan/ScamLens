# ScamLens

ScamLens is a beginner-friendly Django MVP that turns suspicious messages, screenshots and URLs into cautious, explainable risk guidance. It runs immediately in deterministic Demo Analysis Mode, and optionally uses Gemini for multimodal analysis.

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
