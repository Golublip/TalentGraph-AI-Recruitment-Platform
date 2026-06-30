# TalentGraph AI — Feature Inventory

This document defines the features engineered by the TalentGraph AI system to evaluate candidate fit, role stability, learning velocity, and platform engagement.

---

## 1. Candidate Alignment & Integrity Features

### 1.1 Consistency Score
Measures the logical alignment of the candidate's profile. Lower scores indicate high likelihood of automated generation or exaggeration.
* **Formula**:
  $$Consistency = 1.0 - \text{clip}\left(\frac{\max(0.0, \sum Duration_{job} - YoE_{profile})}{10.0}, 0.0, 1.0\right)$$
  Where a high mismatch (e.g. job history sum exceeds stated YoE by 10+ years) reduces the consistency score to 0.

### 1.2 Honeypot Indicator
A binary flag used to flag impossible profiles.
* **Logic**:
  $$Honeypot = \begin{cases} 
  1 & \text{if } \text{LangChain duration} > 45 \text{ months} \\
  1 & \text{if } \text{Llama 3 duration} > 27 \text{ months} \\
  1 & \text{if } \text{Claude 3.5 duration} > 18 \text{ months} \\
  1 & \text{if } \text{expert skills with 0 duration} \ge 5 \\
  1 & \text{if } \text{any job duration} > YoE_{profile} + 0.5 \\
  1 & \text{if } \text{start\_date} > \text{end\_date in any job} \\
  0 & \text{otherwise}
  \end{cases}$$
* Candidates with `Honeypot == 1` are automatically excluded from the final rankings.

---

## 2. Career Progression & Stability Features

### 2.1 Role Stability (Anti-Job Hopping)
Measures the candidate's average job tenure. Stated in the JD: "Title-chasers who switch companies every 1.5 years are not a fit. We need someone who plans to be here for 3+ years."
* **Formula**:
  $$StabilityScore = \text{clip}\left(\frac{\text{Average Job Duration (Months)}}{36.0}, 0.0, 1.0\right)$$
  An average tenure of 3+ years (36 months) yields a score of 1.0, while frequent switches (e.g., average 12 months) yield a low score (0.33).

### 2.2 Career Growth Index
Measures career progression speed (promotions and title changes).
* **Logic**: Evaluates transition keywords in `career_history` titles:
  * Junior $\rightarrow$ Mid $\rightarrow$ Senior $\rightarrow$ Lead/Staff.
  * Stated as a score from 0.0 to 1.0 based on title tier increases.

### 2.3 Domain Commitment
Measures what percentage of the candidate's career has been spent in the target AI/ML domain.
* **Formula**:
  $$DomainCommitment = \frac{\sum Duration_{\text{AI/ML jobs}}}{TotalDuration_{\text{jobs}}}$$
  Where a job is classified as AI/ML if its title or description matches NLP, ML, Computer Vision, Deep Learning, Embeddings, Search, or Retrieval keywords.

---

## 3. Technical & Behavioral Features

### 3.1 Learning Velocity
Measures how rapidly the candidate acquires verified skills relative to their experience.
* **Formula**:
  $$LearningVelocity = \frac{Count(\text{Skills with Proficiency } \ge \text{ advanced})}{\max(1.0, YoE_{profile})}$$

### 3.2 Community Participation
Reflects the candidate's active contributions to open-source or public projects.
* **Source**: `redrob_signals.github_activity_score`.
* **Mapping**: Stated directly on a 0-100 scale. A value of `-1` (no GitHub linked) defaults to a neutral score of 10.

### 3.3 Skill Evolution Index
Computes a weighted sum of skills based on proficiency, endorsements, and duration.
* **Formula**:
  $$SkillScore = \sum_{s \in Skills} \text{Weight}(Proficiency_s) \times \log(1 + Endorsements_s) \times \min(60, Duration_s)$$

---

## 4. Platform Engagement & Availability

### 4.1 Engagement Factor
Evaluates how active the candidate is on the Redrob platform. A perfect candidate who is inactive is down-weighted.
* **Logic**: Combined metric of `last_active_date` and response rate:
  $$Engagement = \text{RecruiterResponseRate} \times \text{RecencyWeight}(last\_active\_date)$$
  Where `RecencyWeight` decreases linearly if the candidate has not been active in the last 90 days.

### 4.2 Availability Index
Measures how easy the candidate is to hire.
* **Logic**: Combines notice period, relocation, and work mode preferences.
  * Notice period buyout available (Notice $\le$ 30 days is optimal: score 1.0, notice $>$ 90 days: score 0.2).
  * Relocation willingness and location matching:
    $$RelocationScore = \begin{cases}
    1.0 & \text{if location is Noida/Pune or hybrid matches} \\
    0.8 & \text{if willing to relocate} \\
    0.2 & \text{if remote-only and location mismatch}
    \end{cases}$$
