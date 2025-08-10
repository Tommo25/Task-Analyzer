
# AI Complexity Assessment (Rick Nason Framework)

A lightweight web app to classify construction business tasks as **Simple, Complicated, or Complex** and recommend where to **automate** vs **augment** with AI.

## Features
- 1–5 sliders for five diagnostic dimensions (Clarity, Predictability, Judgment, Data, Impact)
- Tunable **weights** and **thresholds**
- CSV **import/export**
- Instant **recommendations** for automation/augmentation
- Quick text report download

## How the classification works
Heuristics emphasise *predictability* and *judgment*, plus adjustable thresholds on a weighted score. This operationalises Rick Nason's Simple/Complicated/Complex lens for initial consultations. Calibrate with your client to reflect local risk appetite and data quality.

## Getting started (local)
```bash
# 1) Create and activate a virtual environment (optional)
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the app
streamlit run app.py
```

## Deploy to Streamlit Community Cloud (free)
1. Push these files to a **public GitHub repo**.
2. Go to **Streamlit Community Cloud** and click **Create app**.
3. Select the repo and set `app.py` as the **main file**.
4. Click **Deploy** – your app builds in a few minutes.

> See Streamlit's official guide for details on file layout, dependencies, and secrets management.

## Customisation ideas
- Add **weights presets** for different business functions (e.g., site ops vs. corporate)
- Add **governance checklists** (privacy, safety, regulatory)
- Generate **PDF reports** with charts
- Integrate **authentication** and save assessments to a database

## Disclaimer
This tool supports a discovery conversation. It does **not** substitute for professional judgment, detailed risk assessment, or formal approvals.
