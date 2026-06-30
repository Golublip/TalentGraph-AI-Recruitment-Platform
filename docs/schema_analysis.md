# TalentGraph AI — Schema Analysis & Relationship Mapping

This document provides a deep-dive analysis of the Redrob Candidate Profile Schema, relationships within the data, and how the system detects and mitigates complex traps like honeypots and keyword stuffers.

---

## 1. Candidate Entity Schema

The candidate dataset consists of a single root object per candidate, containing nested sub-objects and arrays representing different facets of their professional profile and platform activities.

```
Candidate (Root)
 ├── candidate_id (String)
 ├── profile (Object: current status, title, total YoE)
 ├── career_history (Array of Objects: job descriptions, durations, dates)
 ├── education (Array of Objects: degrees, institutions, tiers, grades)
 ├── skills (Array of Objects: names, proficiency, endorsements, durations)
 ├── certifications (Array of Objects: certifications)
 ├── languages (Array of Objects: languages and proficiency)
 └── redrob_signals (Object: platform behavior, activity, preferences)
```

---

## 2. Relational Schema Analysis

### 2.1 The Experience Constraint Equation
A major relationship within the candidate profile is the correlation between the profile's stated total years of experience ($YoE_{profile}$) and the durations of individual jobs in the career history ($Job_{i}$).

Mathematically, for any valid candidate profile:
$$\sum_{i=1}^{N} \frac{Job_{i}.duration\_months}{12.0} \le YoE_{profile} + \epsilon$$

Where:
* $N$ is the number of roles in career history.
* $\epsilon$ is a small buffer (e.g. 0.5 years) representing overlaps (e.g. consulting, internships, dual employment).

If a candidate's job history sum exceeds their stated total experience significantly (e.g., $18$ years of total job history but only $8$ years stated $YoE_{profile}$), this indicates a major data contradiction.

### 2.2 Temporal Chronology
For each job in `career_history`, the timeline must flow forward:
$$start\_date \le end\_date$$
If `end_date` is `null`, it represents the current role, and the start date must be in the past relative to the evaluation date (June 30, 2026).

Similarly, for each education record:
$$start\_year \le end\_year \le 2035$$

---

## 3. Detecting Dataset Traps (Honeypots and Stuffers)

To prevent simple keyword-matching algorithms from succeeding, the competition dataset contains several structural traps. The TalentGraph AI engine implements explicit logical filters to detect these.

### 3.1 Trap 1: Honeypots (Impossible Profiles)
Honeypots are candidates with profiles that violate real-world timelines or logic. If ranked in the top 100 with a rate $>10\%$, the submission is disqualified. 

TalentGraph AI detects honeypots via three specific checks:

1. **Chronological Technology Violations**:
   Technologies have fixed release dates. A candidate claiming years of experience on a tool before it was released is a honeypot.
   * **LangChain**: Stated experience $> 45$ months (Released late 2022).
   * **Llama 3**: Stated experience $> 27$ months (Released April 2024).
   * **Llama 2**: Stated experience $> 36$ months (Released July 2023).
   * **Mamba**: Stated experience $> 30$ months (Released December 2023).
   * **Claude 3.5**: Stated experience $> 18$ months (Released June 2024).
   * **LoRA / QLoRA**: Stated experience $> 60$ months (Released 2021).

2. **Skill Experience Paradox**:
   Candidates claiming "expert" status on a skill with $0$ months of actual usage:
   $$\text{Proficiency} == "expert" \land \text{duration\_months} == 0$$
   An accumulation of these (e.g., $\ge 5$ skills) points to a synthetic honeypot.

3. **Experience Duration Inflation**:
   A single job's duration exceeds the candidate's total years of experience:
   $$\frac{Job_{i}.duration\_months}{12.0} > YoE_{profile} + 0.5$$

### 3.2 Trap 2: Keyword Stuffers
Keyword stuffers are non-technical candidates (e.g. "Marketing Manager", "HR Manager", "Content Writer") who list dozens of advanced AI/ML skills in their profile to rank highly on naive search engines.
* **Detection**: Cross-reference the candidate's `current_title` and past job titles against a list of non-technical roles. A "Marketing Manager" with 9 "AI core skills" is down-weighted to 0.

### 3.3 Trap 3: Plain-Language Tier 5s
These candidates use polished, recruiter-friendly prose in their summaries, but lack actual credentials:
* Stated Tier-4 or unknown education.
* Low connection counts and endorsements.
* Minimal actual experience at software/product companies.
* **Detection**: Check education tiering, connection counts, and the ratio of endorsements to stated skill proficiency.
