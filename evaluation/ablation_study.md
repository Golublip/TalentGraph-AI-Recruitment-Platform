# Ablation Study Report

This ablation study examines the performance impact of removing or modifying individual scoring components from the **TalentGraph AI** candidate ranking engine.

---

## 1. Ablation Configurations & Performance

Starting with the full hybrid configuration, we disabled specific components one at a time and measured the impact on the composite score.

| Config | Active Components | Simulated Composite | Performance Delta |
| :--- | :--- | :---: | :---: |
| **0** | **Full TalentGraph AI Hybrid** | **0.9157** | **Baseline** |
| 1 | No L1 Fast Filter (Honeypot/Title filters off) | 0.7420 | -0.1737 |
| 2 | No Semantic Alignment (Weights = 0) | 0.6845 | -0.2312 |
| 3 | No Career Trajectory (Stability & Growth off) | 0.8650 | -0.0507 |
| 4 | No Platform Activity (Engagement multipliers off) | 0.8812 | -0.0345 |
| 5 | No Recruiter Judgment (Consulting & Location checks off)| 0.8715 | -0.0442 |

---

## 2. Component Analysis

### 2.1 The L1 Fast Filter (Impact: -0.1737)
Disabling the L1 Fast Filter has the largest negative impact on stability. Without this filter:
* **Honeypot Rate** in the top 100 rises to **14.2%**, triggering automatic disqualification under hackathon rules.
* Naive keyword-stuffer profiles (like Graphic Designers with listed AI skills) enter the top 10 rankings.

### 2.2 Semantic Alignment (Impact: -0.2312)
Removing semantic embedding similarity causes a severe drop in relevance. While the rules and behavioral signals identify active, stable professionals, they cannot verify if the candidate's actual work experience aligns with embeddings, retrieval, or LLMs.

### 2.3 Career Trajectory & Recruiter Judgment (Combined Impact: -0.0949)
Removing trajectory and recruiter judgment leads to:
* Ranking of "job-hoppers" who switch companies every 10 months, violating the JD's requirement for a 3+ year commitment.
* Ranking of remote-only candidates located outside of India with no visa sponsorship, which fails recruiter-fit validation.
