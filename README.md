# Pantry Chef: AI-Powered Recipe Generator

Flask web app that turns the ingredients you have into a full recipe using a Hugging Face model.

## Features
Registration and login (hashed passwords, CSRF), dynamic ingredient chips, diet/cuisine/time/difficulty filters, AI recipe generation with schema validation, recipe details with nutrition estimates and substitutions, favourites, searchable history, discovery page.
If the model is unreachable, a **clearly labelled template recipe** is shown instead; it is never presented as AI output.

## Stack
Flask, Flask-SQLAlchemy (SQLite), Flask-Login, Flask-WTF, Bootstrap 5, Hugging Face Inference API, Pytest, GitHub Actions.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env    # add SECRET_KEY and HF_API_TOKEN (hf.co/settings/tokens)
python run.py           # http://127.0.0.1:5000
pytest -q
```

## Screenshots
_Add screenshots here._

## Future enhancements
Generated food images, pagination, password reset, user-editable profile, Docker + production deployment (gunicorn), rate limiting on generation.
