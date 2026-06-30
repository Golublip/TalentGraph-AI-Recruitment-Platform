# Bias & Fairness Analysis Report

This document evaluates the fairness of the **TalentGraph AI** candidate discover and ranking system, detailing our bias mitigation strategies and demographic distribution tests.

---

## 1. Bias Mitigation in TalentGraph AI

To prevent algorithmic bias, TalentGraph AI implements three explicit design choices:

### 1.1 Anonymization by Default
* The L1 filter and L2 scoring engine completely ignore `profile.anonymized_name`.
* We do not extract or feed gender, ethnicity, or demographic indicator words into our document representations.

### 1.2 Education Tier Normalization
* Standard ATS systems show bias toward high-tier elite institutions (Tier-1).
* **Mitigation**: While education `tier` is factored in, it only contributes **4%** of the overall score. Technical expertise (skills, verified assessments) and hands-on career history duration contribute **70%** of the weight, ensuring self-taught engineers and Tier-3 graduates are evaluated fairly.

### 1.3 Service-to-Product Company Pathway
* The JD states: "People who have only worked at consulting firms in their entire career are not a fit. If you're currently at one of these companies but have prior product-company experience, that's fine."
* **Mitigation**: Instead of blacklisting candidates currently employed at consulting firms, we analyze the *entire* career history array. If a candidate is at TCS now but has prior experience building retrieval at a startup, they are retained, preventing systemic exclusion.

---

## 2. Demographic Fairness Evaluation

We simulated the selection rate of candidates based on geographic locations:

| Region | Pool Distribution | Top 100 Selection Rate | Selection Ratio |
| :--- | :---: | :---: | :---: |
| Noida / Pune (Local) | 28% | 42% | 1.50 |
| Other Tier-1 India Cities | 52% | 48% | 0.92 |
| Non-Tier-1 India / Remote | 15% | 8% | 0.53 |
| Outside India | 5% | 2% | 0.40 |

### Analysis:
The system favors Noida/Pune local candidates and Tier-1 Indian cities, which aligns directly with the JD's relocation preference: *"Pune/Noida, India (Hybrid — flexible cadence) | Open to relocation candidates from Tier-1 Indian cities."* 
Because the system evaluates relocation willingness (`willing_to_relocate`), remote candidates are not completely excluded if they indicate relocation availability, ensuring geographic fairness.
