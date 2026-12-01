<div align="center">

# ✦ Wellness Tracker

**Make small habits feel measurable.**

Track your food, water, steps, and weight, plan meals for your workout goal, get recipe ideas, and compete with friends, all in one place.

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-000000?logo=flask&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-PyMongo-47A248?logo=mongodb&logoColor=white)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)
![Course](https://img.shields.io/badge/SJSU-CS%20160-0055A2)

</div>

---

## ✨ Features

| Feature | What it does |
|---|---|
| **Nutrition tracking** | Log foods with calories, protein, carbs, and fat. |
| **Macronutrient tracking** | See your daily, weekly, and monthly protein, carb, and fat totals. |
| **Water intake** | Log water in fl oz and watch your progress toward a daily goal. |
| **Step tracking** | Record daily steps and see your trends over time. |
| **Step groups** | Create or join a group with a code and race your friends on a daily, weekly, or monthly leaderboard. |
| **Weight tracking** | Log your weight and see your progress over time. |
| **Workout meal planning** | Pick a goal (cut / maintain / bulk) and activity level to get daily calorie and macro targets, see what's left today, and get meal ideas. |
| **Smart recipes** | A built-in recommender gives each recipe a **% match** based on your meal choice, calories left, workout goal, ingredients you have, and cooking time. It explains why, shrinks portions to fit your day, and lets you log a recipe in one click. |
| **Accounts** | Sign up and log in with hashed passwords. Every page needs a login, and you only see your own data. |

### How Smart recipes picks your meal

```
 Your meal plan + what you ate today
              │
              ▼
   ┌──────────────────────┐
   │ 1. Filter by diet    │  vegan · vegetarian · high protein
   │ 2. Fit the portion   │  e.g. 0.75x so it fits calories left
   │ 3. Score 0–99%       │  meal · calories · goal · ingredients · time
   │ 4. Explain the pick  │  "High protein for your cut goal"
   └──────────────────────┘
              │
              ▼
     Top 3 recipes → Log this meal
```

---

## 🛠️ Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Flask (Blueprints) |
| Database | MongoDB via PyMongo, with an in-memory fallback for local development |
| Frontend | Jinja2 templates, HTML, CSS, JavaScript |
| Config | python-dotenv |
| Testing | unittest / pytest |

---

## 🚀 Getting started

### 1. Clone the repo

```bash
git clone https://github.com/alexei-tryshev/CS160ProjectTeam3.git
cd CS160ProjectTeam3
```

### 2. Create a virtual environment and install packages

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set up your environment variables

```bash
cp .env.example .env
```

Open `.env` and set your own `SECRET_KEY`. Keep `MONGO_URI` as it is for a local MongoDB, or paste your MongoDB Atlas connection string.

> ⚠️ **Never commit `.env`.** Only `.env.example` is tracked.

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Signs login sessions | `development-only-secret` |
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017` |
| `MONGO_DB_NAME` | Database name | `wellness_tracker` |
| `MONGO_SERVER_SELECTION_TIMEOUT_MS` | How long to wait for MongoDB | `1000` |
| `ALLOW_MEMORY_FALLBACK` | Use an in-memory database if MongoDB is down | `true` |

### 4. Run the app

```bash
python app.py
```

Open **http://127.0.0.1:5000**, create an account, and start tracking!

<details>
<summary><b>macOS: "Access to 127.0.0.1 was denied" (403)?</b></summary>

<br>

AirPlay Receiver uses port 5000 on Macs. Run the app on another port:

```bash
flask --app app run --debug --port 5001
```

Then open **http://127.0.0.1:5001**. Or turn off *System Settings → General → AirDrop & Handoff → AirPlay Receiver*.

</details>

<details>
<summary><b>No MongoDB installed?</b></summary>

<br>

That's fine for development. You'll see a "MongoDB is unavailable" warning, and the app will use an in-memory database instead. Your data resets when the app stops.

</details>

---

## 🧪 Running tests

```bash
pip install pytest
python -m pytest -q
```

Tests run against the in-memory database. Tests that need a real MongoDB are skipped automatically when one isn't running.

---

## 🗂️ Project structure

```
CS160ProjectTeam3/
├── app.py
├── features.py
├── repository.py
├── schema.py
├── validation.py
├── summaries.py
├── groups.py
├── meal_plan.py
├── recipes.py
├── blueprints/
│   ├── auth.py
│   ├── access.py
│   ├── main.py
│   ├── nutrition.py
│   ├── water.py
│   ├── steps.py
│   ├── weight.py
│   ├── tracking.py
│   ├── groups.py
│   ├── meal_plan.py
│   ├── recipes.py
│   └── api.py
├── templates/
├── static/
├── tests/
├── requirements.txt
└── .env.example
```

---

## 🔌 API

All endpoints are under `/api`. Everything except the health check needs a logged-in session (otherwise you get `401`).

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check (public) |
| `GET` / `POST` | `/api/entries/<feature>` | List or add entries for `nutrition`, `water`, `steps`, or `weight` |
| `GET` / `PUT` / `DELETE` | `/api/entries/<feature>/<entry_id>` | Get, update, or delete one entry |

---

## 👩‍💻 Team

**Team 3** · CS 160 · San José State University

| Name | GitHub |
|---|---|
| **Alexei Tryshev** | [@alexei-tryshev](https://github.com/alexei-tryshev) 
| **Joyce Liu** | [@joliu8](https://github.com/joliu8) 
| **Yadanar Lin** | [@Yadanar-Lin](https://github.com/Yadanar-Lin) 

<div align="center">

---

Made with 💚 by Team 3 · *Small habits. Clearer progress.*

</div>
