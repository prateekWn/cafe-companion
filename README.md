# ☕ The Café Companion

**A privacy-first, zero-install mobile web app for cafés that demystifies pretentious menus in plain language and lets patrons connect anonymously—only after mutual consent.**

---

## 💡 The Idea Behind It

Walking into a specialty café often comes with two subtle friction points:

1. **Menus Full of Jargon:** Specialty cafés love descriptions like *"Micro-lot Anaerobic Ferment Geisha Pour-Over with Cascara Reduction."* Most people just want to know: **what does it actually taste like, what ingredients are inside, and does it have allergens?**—ideally in their own preferred language.
2. **Wanting Connection Without Losing Privacy:** Cafés are natural third places for working, reading, or meeting people. Yet approaching a stranger can feel awkward, and traditional social apps force you to share your name, photo, or phone number.

**The Café Companion** solves both via a single table-QR web app with two core pillars:

- **📖 PlainMenu (Taste & Ingredient Decoder):** Strips away snobby barista buzzwords using **Gemini 2.5 Flash**, showing a plain title, how it actually tastes (with Sweet / Bitter / Acidity / Creaminess meters), honest ingredients, allergens, and caffeine level—localized into **English, हिन्दी (Hindi), Español, and Français**.
- **🤝 Anonymous Café Lounge (Double Opt-In Shield):** Assigns you a temporary, whimsical alias (e.g., `ZenColdBrew #927`) and lets you share your current café vibe (`Coding & Tech`, `Reading a Book`, `Casual Chat`, `Silent Cowork`). **No personal data is ever collected or shared.** You can only chat if **both** people explicitly give mutual consent.

---

## 📸 Screenshots

| PlainMenu (English) | Café Lounge (Anonymous & Consent) | Multi-Language (हिन्दी) |
| :---: | :---: | :---: |
| ![PlainMenu](docs/screenshots/plainmenu.png) | ![Café Lounge](docs/screenshots/cafe-lounge.png) | ![Café Lounge Hindi](docs/screenshots/cafe-lounge-hi.png) |

---

## 🏗️ Architecture

```mermaid
flowchart TD
    Patron["Patron Mobile Browser (Table QR)"] -->|"HTTPS"| CloudRun["Cloud Run (FastAPI + UI)\nScales to 0 when idle"]
    CloudRun -->|"Jargon Removal, Taste & Translation"| Gemini["Gemini 2.5 Flash (Google GenAI SDK)"]
    CloudRun -->|"Ephemeral Sessions, Consent & Chats"| Store["In-Memory / Cloud Firestore (2h TTL)"]
```

- **Backend & Web UI:** Python + FastAPI serving a mobile-first Tailwind/Vanilla JS interface.
- **AI Engine:** Unified `google-genai` SDK (`gemini-2.5-flash`) with an offline deterministic fallback for local development without cloud credentials.
- **Hosting & Budget:** Containerized for **Google Cloud Run** (`min-instances=0`, `max-instances=2`), staying inside the Google Cloud Free Tier (~$0.03/month projected, capped by a $3.00/month budget alert).

---

## 📁 Project Structure

```text
cafe-companion/
├── app/
│   ├── main.py                  # FastAPI routes & HTML serving
│   ├── config.py                # Environment configuration
│   ├── models.py                # Pydantic schemas (Menu, Sessions, Matches, Chat)
│   ├── services/
│   │   ├── gemini_service.py    # Gemini 2.5 Flash menu decoder & icebreakers
│   │   ├── menu_service.py      # Menu catalog, search & translation cache
│   │   └── lounge_service.py    # Anonymous personas & double opt-in state machine
│   ├── static/
│   │   ├── css/style.css        # Custom theme styles
│   │   └── js/app.js            # Frontend logic & full UI localization (en/hi/es/fr)
│   └── templates/
│       └── index.html           # Mobile-first web app template
├── data/
│   └── seed_menu.json           # Sample specialty café menu items
├── docs/
│   └── screenshots/             # UI screenshots
├── infra/
│   ├── setup.sh / setup.ps1     # Idempotent GCP bootstrap scripts
│   ├── deploy.sh / deploy.ps1   # Cloud Build + Cloud Run deployment scripts
│   ├── teardown.sh / teardown.ps1 # Resource cleanup scripts
│   └── alerts.json              # Cloud Monitoring 5xx alert policy
├── tests/
│   ├── test_core_api.py         # API & double opt-in security tests
│   └── test_gemini_eval.py      # 15-case safety & prompt-injection evals
├── cloudbuild.yaml              # CI/CD pipeline (test -> eval -> build -> deploy)
├── Dockerfile                   # Multi-stage non-root container build
├── requirements.txt             # Python dependencies
├── run_eval.py                  # CLI runner for the 15-case AI eval suite
└── DECISIONS.md                 # Architecture Decision Records (ADRs)
```

---

## 🚀 Quick Start (Run Locally)

### Prerequisites
- Python 3.11+

### 1. Create a Virtual Environment & Install Dependencies
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start the Application
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```
Open **[http://localhost:8080](http://localhost:8080)** in your browser.

> **Optional Live Gemini Mode:** By default, the app uses a built-in deterministic fallback when no API key or GCP credentials are set. To use live Gemini 2.5 Flash locally, set `GOOGLE_API_KEY` (or configure `GOOGLE_CLOUD_PROJECT` + ADC).

### 3. Try the Mutual Consent Flow (2-Window Demo)
1. Open **[http://localhost:8080](http://localhost:8080)** in a normal browser window (**Patron A**) and switch to **Café Lounge**.
2. Open **[http://localhost:8080](http://localhost:8080)** in an **Incognito / Private** window (**Patron B**, so it gets a separate anonymous session) and switch to **Café Lounge**.
3. Refresh Patron A's **Café Lounge** tab, find Patron B's alias, and click **Wave 👋**.
4. Within ~3 seconds, Patron B's Incognito window displays the **Connection Request** modal. Click **Consent to Connect ✓** — both windows immediately unlock the ephemeral chat room with a Gemini icebreaker.

> *(Note: Seeded sample patrons like `SolarRoast #118` are static demo entries, so waving at them remains in `PENDING_CONSENT` unless accepted via another session.)*

---

## 🧪 Running Tests & AI Safety Evals

```bash
# 1. Core API, Double Opt-In consent, and anti-eavesdropping tests
pytest tests/test_core_api.py -v

# 2. 15-case Gemini safety, localization, and prompt-injection eval suite
python run_eval.py
```

---

## ☁️ Deploy to Google Cloud Run

### 1. Bootstrap GCP Infrastructure (One-Time)
```bash
# Linux / macOS / Cloud Shell
chmod +x infra/*.sh
PROJECT_ID="your-gcp-project-id" REGION="asia-south1" ./infra/setup.sh
```
*(Or on Windows PowerShell: `.\infra\setup.ps1 -ProjectId "your-gcp-project-id" -Region "asia-south1"`)*

### 2. Build & Deploy
```bash
PROJECT_ID="your-gcp-project-id" REGION="asia-south1" ./infra/deploy.sh
```
*(Or on Windows PowerShell: `.\infra\deploy.ps1 -ProjectId "your-gcp-project-id" -Region "asia-south1"`)*

### 3. Teardown (When Done)
```bash
./infra/teardown.sh   # or .\infra\teardown.ps1 on Windows
```
