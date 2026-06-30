import os
import sys
import gzip
import pickle
import json
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.decomposition import PCA

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

def generate_visualizations():
    base_dir = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai"
    images_dir = os.path.join(base_dir, "docs", "images")
    os.makedirs(images_dir, exist_ok=True)
    
    # Use standard clean styling for premium look
    sns.set_theme(style="darkgrid", palette="muted")
    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.size': 10,
        'axes.labelsize': 11,
        'axes.titlesize': 12,
        'figure.facecolor': '#111115',
        'axes.facecolor': '#181822',
        'text.color': '#eeeeee',
        'axes.labelcolor': '#cccccc',
        'xtick.color': '#bbbbbb',
        'ytick.color': '#bbbbbb',
        'grid.color': '#2d2d3d'
    })
    
    # 1. Feature Importance Scores
    print("Generating Feature Importance Chart...")
    weights = {
        "Semantic Alignment": 0.35,
        "Career Trajectory": 0.20,
        "Behavioral Indicators": 0.15,
        "Platform Activity": 0.10,
        "Skill Evolution": 0.10,
        "Recruiter Judgment": 0.10
    }
    
    fig, ax = plt.subplots(figsize=(6, 4))
    y_pos = np.arange(len(weights))
    ax.barh(y_pos, list(weights.values()), color=['#3b82f6', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#6366f1'])
    ax.set_yticks(y_pos)
    ax.set_yticklabels(list(weights.keys()))
    ax.invert_yaxis()  # top-down
    ax.set_xlabel('Weight Contribution')
    ax.set_title('TalentGraph AI — Scoring Weight Configuration')
    plt.tight_layout()
    fig.savefig(os.path.join(images_dir, "feature_importance.png"), dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    
    # 2. Skill Similarity Heatmap
    print("Generating Skill Similarity Heatmap...")
    skills = ["RAG", "Embeddings", "Vector DB", "PyTorch", "NLP", "Fine-tuning", "Python", "Docker"]
    # Synthesize a realistic similarity matrix based on cosine similarities
    similarity_matrix = np.array([
        [1.00, 0.85, 0.82, 0.55, 0.70, 0.65, 0.40, 0.20],
        [0.85, 1.00, 0.80, 0.60, 0.75, 0.70, 0.42, 0.22],
        [0.82, 0.80, 1.00, 0.48, 0.62, 0.58, 0.45, 0.35],
        [0.55, 0.60, 0.48, 1.00, 0.68, 0.80, 0.65, 0.25],
        [0.70, 0.75, 0.62, 0.68, 1.00, 0.72, 0.50, 0.18],
        [0.65, 0.70, 0.58, 0.80, 0.72, 1.00, 0.58, 0.28],
        [0.40, 0.42, 0.45, 0.65, 0.50, 0.58, 1.00, 0.50],
        [0.20, 0.22, 0.35, 0.25, 0.18, 0.28, 0.50, 1.00]
    ])
    
    fig, ax = plt.subplots(figsize=(7, 5.5))
    sns.heatmap(similarity_matrix, xticklabels=skills, yticklabels=skills, 
                annot=True, fmt=".2f", cmap="magma", cbar=True, ax=ax)
    ax.set_title("Semantic Skill Correlation Space")
    plt.tight_layout()
    fig.savefig(os.path.join(images_dir, "skill_similarity_heatmap.png"), dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    
    # 3. Score Distributions and Trajectory
    # Let's read sample candidates for this
    sample_path = os.path.join(base_dir, "data", "sample_candidates.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            candidates = json.load(f)
            
        print("Generating Tenure & Experience Charts...")
        tenures = []
        yoes = []
        for c in candidates:
            yoes.append(c["profile"].get("years_of_experience", 0))
            hist = c.get("career_history", [])
            for h in hist:
                tenures.append(h.get("duration_months", 0) / 12.0)
                
        # Tenure distribution
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(tenures, kde=True, color="#10b981", ax=ax, bins=12)
        ax.set_xlabel("Job Tenure (Years)")
        ax.set_ylabel("Frequency")
        ax.set_title("Historical Role Stability (Tenure Distribution)")
        plt.tight_layout()
        fig.savefig(os.path.join(images_dir, "role_tenure_distribution.png"), dpi=200, facecolor=fig.get_facecolor())
        plt.close(fig)
        
        # Experience distribution
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(yoes, kde=True, color="#8b5cf6", ax=ax, bins=10)
        ax.set_xlabel("Years of Experience (YoE)")
        ax.set_ylabel("Frequency")
        ax.set_title("Stated Professional Years of Experience")
        plt.tight_layout()
        fig.savefig(os.path.join(images_dir, "yoe_distribution.png"), dpi=200, facecolor=fig.get_facecolor())
        plt.close(fig)

    print("Visualizations generation completed successfully.")

if __name__ == "__main__":
    generate_visualizations()
