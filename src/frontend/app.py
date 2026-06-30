import os
import sys
import json
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from src.ingestion.parser import detect_honeypot, calculate_consistency_score
from src.ranking.scorer import CandidateScorer
from src.agents.reasoner import CandidateReasoner

# Set page config for a premium dashboard look
st.set_page_config(
    page_title="TalentGraph AI — Candidate Matching Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark Mode / Sleek Glassmorphism)
st.markdown("""
<style>
    .main-header {
        font-family: 'Outfit', 'Inter', sans-serif;
        font-size: 2.8rem;
        background: linear-gradient(135deg, #a78bfa, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #9ca3af;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #1e1e24;
        border: 1px solid #2e2e38;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #3b82f6;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<div class="main-header">TalentGraph AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Beyond Keywords: Agentic Candidate Understanding & Trustworthy Ranking</div>', unsafe_allow_html=True)

# Sidebar configurations
st.sidebar.image("https://raw.githubusercontent.com/google/material-design-icons/master/png/social/people/materialicons/48dp/2x/baseline_people_black_48dp.png", width=60)
st.sidebar.title("Configuration")

# Slider Weights
st.sidebar.subheader("Scoring weights")
w_semantic = st.sidebar.slider("Semantic Alignment", 0.0, 1.0, 0.35, 0.05)
w_trajectory = st.sidebar.slider("Career Trajectory", 0.0, 1.0, 0.20, 0.05)
w_behavioral = st.sidebar.slider("Behavioral Indicators", 0.0, 1.0, 0.15, 0.05)
w_activity = st.sidebar.slider("Platform Activity", 0.0, 1.0, 0.10, 0.05)
w_skills = st.sidebar.slider("Skill Evolution", 0.0, 1.0, 0.10, 0.05)
w_recruiter = st.sidebar.slider("Recruiter Judgment", 0.0, 1.0, 0.10, 0.05)

# Normalize weights
total_weight = w_semantic + w_trajectory + w_behavioral + w_activity + w_skills + w_recruiter
if abs(total_weight - 1.0) > 0.01:
    st.sidebar.warning(f"Weights sum to {total_weight:.2f}. They will be automatically normalized to 1.0.")

weights = {
    "semantic_alignment": w_semantic / total_weight,
    "career_trajectory": w_trajectory / total_weight,
    "behavioral_indicators": w_behavioral / total_weight,
    "platform_activity": w_activity / total_weight,
    "skill_evolution": w_skills / total_weight,
    "recruiter_judgment": w_recruiter / total_weight
}

# Main Panel
st.subheader("Candidate Pool")

# Load candidate data
base_dir = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai"
sample_path = os.path.join(base_dir, "data", "sample_candidates.json")

if os.path.exists(sample_path):
    with open(sample_path, "r", encoding="utf-8") as f:
        sample_candidates = json.load(f)
else:
    sample_candidates = []

st.write(f"Loaded {len(sample_candidates)} candidates from `{os.path.basename(sample_path)}`.")

# Run ranking logic on the sample candidates
scorer = CandidateScorer(weights=weights)
reasoner = CandidateReasoner()

processed_candidates = []
skipped_honeypots = 0

for c in sample_candidates:
    is_hp, reasons = detect_honeypot(c)
    if is_hp:
        skipped_honeypots += 1
        continue
    
    # Generate mock similarity score (for the demo, since we don't load the full PyTorch model on startup)
    # If the precomputed cache has it, we could use it, but since it's the 50 sample candidates:
    # We can assign reasonable mock similarities based on their title matching "ML", "AI", or "Data Science"
    title = c.get("profile", {}).get("current_title", "").lower()
    if "ai" in title or "ml" in title or "nlp" in title:
        sim = 0.78
    elif "data scientist" in title or "search" in title:
        sim = 0.65
    elif "engineer" in title:
        sim = 0.45
    else:
        sim = 0.25
        
    c["semantic_similarity"] = sim
    scorer.calculate_final_score(c, sim)
    processed_candidates.append(c)

# Sort and rank
processed_candidates.sort(key=lambda x: (-x["final_score"], x["candidate_id"]))

# Display overall metrics
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown('<div class="metric-card"><div class="metric-value">50</div><div class="metric-label">Sample Pool Size</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{len(processed_candidates)}</div><div class="metric-label">Valid Profiles</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-card"><div class="metric-value">{skipped_honeypots}</div><div class="metric-label">Disqualified Honeypots</div></div>', unsafe_allow_html=True)
with m4:
    best_candidate = processed_candidates[0]["profile"]["anonymized_name"] if processed_candidates else "N/A"
    st.markdown(f'<div class="metric-card"><div class="metric-value" style="font-size:1.4rem; padding-top:0.4rem;">{best_candidate}</div><div class="metric-label">Top Fit Candidate</div></div>', unsafe_allow_html=True)

st.write("")

# Table of Ranked Candidates
st.subheader("Ranked Candidates (Top Fit First)")

table_data = []
for idx, c in enumerate(processed_candidates):
    rank = idx + 1
    prof = c.get("profile", {})
    signals = c.get("redrob_signals", {})
    reasoning = reasoner.generate_reasoning(c, rank)
    
    table_data.append({
        "Rank": rank,
        "Name": prof.get("anonymized_name"),
        "Title": prof.get("current_title"),
        "Experience (Yrs)": prof.get("years_of_experience"),
        "Location": prof.get("location"),
        "Final Score": round(c["final_score"], 4),
        "Semantic": round(c["scores"]["semantic_alignment"], 2),
        "Trajectory": round(c["scores"]["career_trajectory"], 2),
        "Activity": round(c["scores"]["platform_activity"], 2),
        "Recruiter Explanation": reasoning
    })

df = pd.DataFrame(table_data)
st.dataframe(df, use_container_width=True)

# Visualizations Layout
st.subheader("Analytics & Insights")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Final Score Distribution**")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot([c["final_score"] for c in processed_candidates], kde=True, color="#3b82f6", bins=10, ax=ax)
    ax.set_xlabel("Final Match Score")
    ax.set_ylabel("Count")
    st.pyplot(fig)

with col2:
    st.markdown("**Trade-off analysis: Semantic Alignment vs. Career Trajectory**")
    fig, ax = plt.subplots(figsize=(6, 4))
    x_val = [c["scores"]["semantic_alignment"] for c in processed_candidates]
    y_val = [c["scores"]["career_trajectory"] for c in processed_candidates]
    sns.scatterplot(x=x_val, y=y_val, color="#a78bfa", s=80, ax=ax)
    ax.set_xlabel("Semantic Similarity")
    ax.set_ylabel("Career Trajectory Score")
    st.pyplot(fig)
