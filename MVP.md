# Pantry Chef — MVP Overview (Expo Guide)

## 1. Elevator Pitch
**Pantry Chef** is an AI-powered Flask web application that turns the ingredients you already have in your kitchen into complete, structured recipes. Users enter available ingredients, pick dietary, cuisine, time, and difficulty preferences, and receive a full recipe with step-by-step instructions, estimated nutrition, and smart ingredient substitutions—plus saved favourites, searchable history, and a community discovery feed.

---

## 2. Problem & Solution
- **Problem:** Home cooks often have leftover or scattered ingredients and struggle to decide what to cook without buying extra groceries or wasting food.
- **Solution:** Pantry Chef generates tailored recipes directly from a user's pantry list using a large language model (`meta-llama/Llama-3.1-8B-Instruct` via the Hugging Face Inference Router), validates the output into a strict JSON schema, and guarantees reliability by falling back to a **clearly labelled template recipe** if the AI model is unavailable.

---

## 3. Core MVP Features

### User Accounts & Security (`app/routes/auth.py`)
- Registration, login, logout, and profile view (`/register`, `/login`, `/logout`, `/profile`).
- Passwords hashed with `werkzeug.security` (`generate_password_hash` / `check_password_hash`).
- Session management via `Flask-Login` with `HttpOnly` and `SameSite=Lax` cookies.
- CSRF protection across forms via `Flask-WTF` (`CSRFProtect`), plus open-redirect protection on login `next` URLs.

### Pantry Input & AI Recipe Generation (`app/routes/recipes.py`, `app/services/ai_service.py`)
- Interactive dashboard (`/dashboard`) with dynamic ingredient chips (up to 15 ingredients) and quick-add suggested staples (`Tomato`, `Onion`, `Potato`, `Egg`, `Rice`, `Chicken`, `Garlic`, `Paneer`, `Spinach`, `Coconut`).
- Preference filters:
  - **Diet:** Vegetarian, Non-Vegetarian, Vegan, Keto, Gluten-Free, Dairy-Free
  - **Cuisine:** Any Cuisine, Indian, Kerala, Chinese, Italian, Mexican, Continental
  - **Time:** Under 15 minutes, 15–30 minutes, 30–60 minutes, More than 60 minutes
  - **Difficulty:** Easy, Medium, Hard
- AI prompt engineering & strict JSON validation (`title`, `ingredients`, `instructions`, `preparation_time`, `cooking_time`, plus optional `description`, `difficulty`, `servings`, `nutrition`, `tags`).
- **Transparent fallback:** If `HF_API_TOKEN` is missing or the API fails, a clearly labelled template recipe (`source="fallback"`) is shown with a warning banner—never disguised as AI output.

### Recipe Details & Smart Substitutions (`app/services/recipe_service.py`)
- Dedicated recipe page (`/recipe/<id>`) showing ingredients with quantities, numbered instructions, prep/cook/total time, servings, and estimated nutrition (`calories`, `protein_g`, `carbs_g`, `fat_g`).
- Automatic ingredient substitution suggestions for 10 common pantry items (`butter`, `milk`, `egg`, `rice`, `chicken`, `onion`, `potato`, `tomato`, `cream`, `flour`) with explanations of how each swap affects the dish.

### Favourites, History & Discovery
- **Saved Favourites (`/favourites/`):** One-click save/unsave toggle (`/favourites/toggle/<id>`) backed by a unique `(user_id, recipe_id)` constraint.
- **Searchable History (`/history/?q=...`):** Search past generated recipes by title or ingredient, with ownership-verified deletion (`/history/delete/<id>`, returning `403` for other users).
- **Discover Feed (`/discover`):** Curated sections for *Recently generated*, *Quick meals* (≤ 30 min), *Healthy* (≤ 400 calories), *Budget-friendly* (≤ 6 ingredients), and *Popular* (most favourited).

---

## 4. Tech Stack & Architecture

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12, Flask 3.0.3 (Blueprints + App Factory) |
| Database / ORM | Flask-SQLAlchemy (SQLite locally, PostgreSQL-ready for Vercel) |
| Auth & Security | Flask-Login, Flask-WTF (CSRF), Werkzeug password hashing |
| Frontend | Jinja2 templates, Bootstrap 5.3, custom CSS & JS |
| AI Model | Hugging Face Router (`router.huggingface.co/v1/chat/completions`, `meta-llama/Llama-3.1-8B-Instruct`) |
| Testing & CI | Pytest (6 automated tests) + GitHub Actions (`.github/workflows/ci.yml`) |
| Hosting | Vercel Python Fluid Compute (`main.py`, `vercel.json`, `.python-version`) |

### Database Models (`app/models.py`)
- `User` — `id`, `username`, `email`, `password_hash`, `created_at`
- `Recipe` — `id`, `title`, `description`, `ingredients` (JSON), `instructions` (JSON), `preparation_time`, `cooking_time`, `difficulty`, `servings`, `nutrition` (JSON), `substitutions` (JSON), `source` (`ai` or `fallback`), `tags`, `created_at`
- `Favourite` — `id`, `user_id`, `recipe_id` (unique pair)
- `RecipeHistory` — `id`, `user_id`, `recipe_id`, `generated_at`

### Project Structure
```text
recipe-generator/
├── app/
│   ├── __init__.py          # App factory, extensions, error handlers, db.create_all()
│   ├── models.py            # SQLAlchemy models
│   ├── routes/              # auth, recipes, favourites, history blueprints
│   ├── services/            # ai_service.py (HF + fallback), recipe_service.py (substitutions)
│   ├── static/              # Custom CSS and JS
│   └── templates/           # Jinja2 HTML views
├── tests/test_app.py        # End-to-end Flask test suite (6 tests)
├── config.py                # Config & TestConfig (env vars, DB URI normalization)
├── run.py                   # Local development entrypoint
├── main.py                  # Vercel WSGI entrypoint
├── vercel.json              # Vercel function configuration
├── .python-version          # Python runtime version for Vercel (3.12)
├── .vercelignore            # Files excluded from Vercel upload
└── requirements.txt         # Pinned Python dependencies
```

---

## 5. Two-Minute Expo Demo Script
1. **Landing & Auth:** Open the landing page, click **Sign up**, and register a fresh user account (shows hashed auth + redirect to dashboard).
2. **Generate a Recipe:** On `/dashboard`, click suggested ingredient chips (e.g., `Egg`, `Tomato`, `Onion`), choose Cuisine (`Indian` or `Kerala`), Time (`15–30 minutes`), Difficulty (`Easy`), and submit.
3. **Walk Through Output:** On `/recipe/<id>`, highlight ingredients, step-by-step instructions, nutrition estimate, and automatic ingredient substitutions (plus the honest template badge if running offline without an HF token).
4. **Save & Search:** Click **Save** to add it to `/favourites/`, then visit `/history/` and filter with the search box (`?q=tomato`).
5. **Discover:** Open `/discover` to show *Quick meals*, *Healthy*, *Budget-friendly*, and *Popular* recipe feeds.
6. **Tests & Reliability:** Mention the automated `pytest` suite covering auth protection, fallback labelling, search, favourites, and `403` ownership checks.

---

## 6. Running Locally & Deploying to Vercel

### Local Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py        # http://127.0.0.1:5000
python -m pytest -q  # 6 tests
```

### Vercel Deployment Checklist
1. Push the repository to GitHub (or deploy with `vercel` CLI).
2. Connect a PostgreSQL database (e.g., Neon or Supabase from the Vercel Marketplace) and set `DATABASE_URL` in Vercel Environment Variables.
3. Set `SECRET_KEY` and `HF_API_TOKEN` in Vercel Environment Variables.
4. Deploy—Vercel detects `main.py` using Python `3.12` and `vercel.json`.

---

## 7. Future Enhancements (Post-MVP)
- AI-generated dish images for each recipe
- Pagination for history and discovery lists
- Email password reset and editable user profiles
- Per-user rate limiting on AI generation
- Docker / multi-worker production tuning
