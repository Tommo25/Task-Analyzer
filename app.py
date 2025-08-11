
import io
import base64
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="AI Complexity Assessment (Nason Framework)", page_icon="🏗️", layout="wide")

# ---- Helper functions ----
DIMENSIONS = [
    {"key": "clarity", "label": "Clarity of Rules (1=unclear, 5=fully rule-based)"},
    {"key": "predictability", "label": "Predictability of Outcomes (1=highly variable, 5=highly predictable)"},
    {"key": "judgment", "label": "Level of Human Judgment Required (1=minimal, 5=very high)"},
    {"key": "data", "label": "Data Availability/Quality (1=scarce/poor, 5=abundant/high)"},
    {"key": "impact", "label": "Impact of Errors (1=low, 5=critical)"},
]

DEFAULT_WEIGHTS = {d["key"]: 1.0 for d in DIMENSIONS}

CATEGORY_COLORS = {
    "Simple": "#2e7d32",        # green
    "Complicated": "#f9a825",   # amber
    "Complex": "#c62828",       # red
}

RECOMMENDATIONS = {
    "Simple": "Automate: rules/RPA, scripts, deterministic bots; standard operating procedures.",
    "Complicated": "Augment + partial automation: GenAI copilots (drafting, summarising), retrieval over knowledge base, workflow orchestration with human-in-the-loop.",
    "Complex": "Augment (decision support): sense-making workshops, experiments, playbooks, simulations; agentic orchestration only with tight guardrails and approvals.",
}

THRESHOLDS = {
    "simple_min": 20,   # total score >= simple_min AND rules below move to complicated/complex
    "complicated_min": 15,  # 15-19 default complicated
}

# Rule-based classifier combining heuristics and thresholds

def classify(row, weights):
    # Weighted score
    keys = [d["key"] for d in DIMENSIONS]
    score = sum(row[k] * weights.get(k, 1.0) for k in keys)
    # Heuristics emphasising predictability and judgment
    clarity = row["clarity"]
    predict = row["predictability"]
    judgment = row["judgment"]

    if predict >= 4 and clarity >= 4 and judgment <= 2:
        category = "Simple"
    elif predict <= 2 or judgment >= 4:
        category = "Complex"
    else:
        # Default by total score bands
        if score >= THRESHOLDS["simple_min"]:
            category = "Simple"
        elif score >= THRESHOLDS["complicated_min"]:
            category = "Complicated"
        else:
            category = "Complex"

    return category, score


def color_category(cat):
    color = CATEGORY_COLORS.get(cat, "#888888")
    return f"background-color: {color}; color: white;"


def get_download_link_from_bytes(data_bytes, filename, mime):
    b64 = base64.b64encode(data_bytes).decode()
    href = f'<a href="data:{mime};base64,{b64}" download="{filename}">Download {filename}</a>'
    return href

# ---- Sidebar ----
st.sidebar.title("Settings")
st.sidebar.markdown("**Weighting** (tune per client)")
weights = {}
for d in DIMENSIONS:
    weights[d["key"]] = st.sidebar.slider(d["label"].split(" (")[0] + " weight", 0.0, 3.0, DEFAULT_WEIGHTS[d["key"]], 0.1)

st.sidebar.markdown("---")
st.sidebar.markdown("**Thresholds**")
THRESHOLDS["simple_min"] = st.sidebar.slider("Simple: weighted score ≥", 5, 30, THRESHOLDS["simple_min"])
THRESHOLDS["complicated_min"] = st.sidebar.slider("Complicated: weighted score ≥", 5, 25, THRESHOLDS["complicated_min"])

st.sidebar.markdown("---")
st.sidebar.info("This tool applies Rick Nason's Simple/Complicated/Complex lens to construction tasks and suggests automation or augmentation strategies. Use it to shape discovery conversations and prioritise pilots.")

# ---- Main ----
st.title("🏗️ AI Complexity Assessment (Rick Nason Framework)")
st.caption("Classify tasks as Simple, Complicated, or Complex and get automation/augmentation recommendations.")

# Session state init
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(columns=["Function", "Task"] + [d["key"].capitalize() for d in DIMENSIONS])

# Data entry form
with st.expander("➕ Add a task", expanded=True):
    cols = st.columns([1,1,1,1,1,1,1])
    function = cols[0].text_input("Function", placeholder="e.g., Procurement")
    task = cols[1].text_input("Task", placeholder="e.g., Subcontractor pre-qualification")

    values = {}
    for i, d in enumerate(DIMENSIONS):
        values[d["key"]] = cols[i+2].slider(d["key"].capitalize(), 1, 5, 3)

    add = st.button("Add to table")
    if add:
        if function and task:
            row = {
                "Function": function,
                "Task": task,
                **{d["key"].capitalize(): values[d["key"]] for d in DIMENSIONS}
            }
            st.session_state.df = pd.concat([st.session_state.df, pd.DataFrame([row])], ignore_index=True)
            st.success("Task added.")
        else:
            st.warning("Please enter both Function and Task.")

# Import CSV
st.markdown("### 📥 Import from CSV (optional)")
uploaded = st.file_uploader("Upload a CSV with columns: Function, Task, Clarity, Predictability, Judgment, Data, Impact", type=["csv"]) 
if uploaded is not None:
    try:
        up_df = pd.read_csv(uploaded)
        expected = ["Function", "Task", "Clarity", "Predictability", "Judgment", "Data", "Impact"]
        missing = [c for c in expected if c not in up_df.columns]
        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            st.session_state.df = pd.concat([st.session_state.df, up_df[expected]], ignore_index=True)
            st.success("CSV rows appended.")
    except Exception as e:
        st.error(f"Could not read CSV: {e}")

# If there is data, compute categories
if len(st.session_state.df) > 0:
    df = st.session_state.df.copy()
    # Compute category & score
    cats, scores = [], []
    for _, r in df.iterrows():
        row = {
            "clarity": int(r["Clarity"]),
            "predictability": int(r["Predictability"]),
            "judgment": int(r["Judgment"]),
            "data": int(r["Data"]),
            "impact": int(r["Impact"]),
        }
        cat, score = classify(row, weights)
        cats.append(cat)
        scores.append(score)

    df["Category"] = cats
    df["Weighted Score"] = np.round(scores, 2)
    df["Recommendation"] = df["Category"].map(RECOMMENDATIONS)

    st.markdown("### 📊 Results")
    st.dataframe(df.style.apply(lambda r: [color_category(r["Category"]) if c=="Category" else "" for c in df.columns], axis=1), use_container_width=True)

    # Summary
    st.markdown("### 🔎 Summary")
    summary = df["Category"].value_counts().reindex(["Simple", "Complicated", "Complex"]).fillna(0).astype(int)
    col1, col2, col3 = st.columns(3)
    col1.metric("Simple", int(summary.get("Simple", 0)))
    col2.metric("Complicated", int(summary.get("Complicated", 0)))
    col3.metric("Complex", int(summary.get("Complex", 0)))

    # Download buttons
    st.markdown("### ⬇️ Export")
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", data=csv_bytes, file_name="assessment_results.csv", mime="text/csv")

    # Generate a lightweight PDF-like text report for now
    report_lines = []
    report_lines.append("AI Complexity Assessment Report")
    report_lines.append(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    report_lines.append("")
    report_lines.append("Weights: " + ", ".join([f"{k}={v}" for k,v in weights.items()]))
    report_lines.append("")
    report_lines.append("Summary:")
    for k in ["Simple","Complicated","Complex"]:
        report_lines.append(f"  - {k}: {int(summary.get(k,0))}")
    report_lines.append("")
    report_lines.append("Top opportunities (by highest score within Simple/Complicated):")
    top = df.sort_values(["Category","Weighted Score"], ascending=[True, False]).head(10)
    for _, r in top.iterrows():
        report_lines.append(f"  - {r['Function']} :: {r['Task']} | {r['Category']} | score {r['Weighted Score']}")

    txt_bytes = "\n".join(report_lines).encode("utf-8")
    st.download_button("Download quick report (.txt)", data=txt_bytes, file_name="assessment_report.txt", mime="text/plain")

else:
    st.info("Add tasks above or import a CSV to begin.")

st.markdown("---")
st.markdown("""
**Guide**
- **Simple**: clear rules & outcomes, low judgment → prioritise automation (RPA/scripts).
- **Complicated**: expertise required but predictable → augment with GenAI copilots and orchestrated workflows, retain human approvals.
- **Complex**: uncertain outcomes, high judgment → augment only; probe-sense-respond, experiments, scenario analysis; use agents with guardrails.

*This tool supports discovery and prioritisation. It does not replace expert review, risk assessment, or governance.*
""")
