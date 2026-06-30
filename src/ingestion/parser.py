import json
import datetime

# Technology maximum ages as of mid-2026 (in months)
TECH_LIMITS = {
    "langchain": 45,
    "llama 3": 27,
    "llama 2": 36,
    "llama": 42,
    "mamba": 31,
    "gemini": 31,
    "claude 3": 28,
    "claude 3.5": 18,
    "gpt-4": 40,
    "chatgpt": 44,
    "lora": 61,
    "qlora": 38,
    "vector databases": 80,
    "bge-m3": 28,
    "cohere": 60,
    "llamaindex": 42
}

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        return None

def detect_honeypot(candidate):
    """
    Checks if a candidate profile contains impossible data (honeypot).
    Returns (is_honeypot, reasons)
    """
    reasons = []
    prof = candidate.get("profile", {})
    yoe = prof.get("years_of_experience", 0.0)
    skills = candidate.get("skills", [])
    history = candidate.get("career_history", [])
    edu = candidate.get("education", [])
    
    # 1. Stated technology duration exceeding actual technology release age
    for s in skills:
        name = s.get("name", "").lower()
        dur = s.get("duration_months", 0)
        for tech, max_dur in TECH_LIMITS.items():
            if tech in name and dur > max_dur:
                reasons.append(f"Skill '{s['name']}' has duration {dur} months (max possible {max_dur})")
                
    # 2. Expert skills with 0 months of duration
    expert_zero_dur = 0
    for s in skills:
        if s.get("proficiency") == "expert" and s.get("duration_months", 0) == 0:
            expert_zero_dur += 1
    if expert_zero_dur >= 5:
        reasons.append(f"{expert_zero_dur} expert skills with 0 duration")
        
    # 3. Individual job duration exceeds total experience
    for h in history:
        job_dur_yrs = h.get("duration_months", 0) / 12.0
        if job_dur_yrs > yoe + 0.5:
            reasons.append(f"Role '{h.get('title')}' duration ({job_dur_yrs:.1f} yrs) exceeds total experience ({yoe} yrs)")
            
    # 4. Job date contradictions
    for h in history:
        start = parse_date(h.get("start_date"))
        end = parse_date(h.get("end_date"))
        if start and end and start > end:
            reasons.append(f"Role '{h.get('title')}' has start date {start} after end date {end}")
            
    # 5. Education date contradictions
    for e in edu:
        start_yr = e.get("start_year")
        end_yr = e.get("end_year")
        if start_yr and end_yr and start_yr > end_yr:
            reasons.append(f"Education at '{e.get('institution')}' has start year {start_yr} after end year {end_yr}")

    # 6. Total duration sum is far larger than total experience
    history_months = sum([h.get("duration_months", 0) for h in history])
    history_years = history_months / 12.0
    if history_years > yoe + 3.0:
        reasons.append(f"Sum of job durations ({history_years:.1f} yrs) exceeds stated YoE ({yoe} yrs)")
        
    return len(reasons) > 0, reasons

def calculate_consistency_score(candidate):
    """
    Consistency score is 1.0 if stated total YoE aligns with job history,
    decreasing as the mismatch grows.
    """
    prof = candidate.get("profile", {})
    yoe = prof.get("years_of_experience", 0.0)
    history = candidate.get("career_history", [])
    
    history_months = sum([h.get("duration_months", 0) for h in history])
    history_years = history_months / 12.0
    
    diff = max(0.0, history_years - yoe)
    if diff <= 0.5:
        return 1.0
    
    # Linear scale down, capping at 0
    score = 1.0 - (diff / 10.0)
    return max(0.0, score)

def parse_candidate(candidate_line):
    c = json.loads(candidate_line)
    is_hp, reasons = detect_honeypot(c)
    c["is_honeypot"] = is_hp
    c["honeypot_reasons"] = reasons
    c["consistency_score"] = calculate_consistency_score(c)
    return c
