import json
import datetime

def parse_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        return None

def inspect():
    candidates_path = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai\data\candidates.jsonl"
    
    anomalies = []
    total = 0
    
    with open(candidates_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            total += 1
            c = json.loads(line)
            cid = c.get("candidate_id")
            prof = c.get("profile", {})
            yoe = prof.get("years_of_experience", 0)
            skills = c.get("skills", [])
            history = c.get("career_history", [])
            edu = c.get("education", [])
            signals = c.get("redrob_signals", {})
            
            # Check 1: Expert skills with 0 duration
            expert_zero_dur = 0
            for s in skills:
                if s.get("proficiency") == "expert" and s.get("duration_months", 0) == 0:
                    expert_zero_dur += 1
            
            # Check 2: Job duration sum exceeds years of experience significantly
            history_months = sum([h.get("duration_months", 0) for h in history])
            history_years = history_months / 12.0
            
            # Check 3: Individual job duration exceeds total experience
            job_exceeds_yoe = False
            for h in history:
                if h.get("duration_months", 0) / 12.0 > yoe + 0.1:
                    job_exceeds_yoe = True
            
            # Check 4: Date contradictions in career history
            date_contradiction = False
            for h in history:
                start = parse_date(h.get("start_date"))
                end = parse_date(h.get("end_date"))
                if start and end and start > end:
                    date_contradiction = True
            
            # Check 5: Education anomalies
            edu_anomaly = False
            for e in edu:
                start_yr = e.get("start_year")
                end_yr = e.get("end_year")
                if start_yr and end_yr and start_yr > end_yr:
                    edu_anomaly = True
                    
            # Check 6: Impossible notice periods or salaries (just checking)
            notice = signals.get("notice_period_days", 0)
            
            # Collect candidates with severe anomalies
            reasons = []
            if expert_zero_dur >= 5:
                reasons.append(f"{expert_zero_dur} expert skills with 0 duration")
            if job_exceeds_yoe:
                reasons.append("job duration exceeds total years of experience")
            if date_contradiction:
                reasons.append("career history start_date > end_date")
            if edu_anomaly:
                reasons.append("education start_year > end_year")
            if history_years > yoe + 3.0:
                reasons.append(f"career history sum ({history_years:.1f} yrs) exceeds profile YoE ({yoe} yrs)")
                
            if reasons:
                anomalies.append({
                    "candidate_id": cid,
                    "name": prof.get("anonymized_name"),
                    "title": prof.get("current_title"),
                    "years_of_experience": yoe,
                    "reasons": reasons
                })
                if len(anomalies) < 20:
                    print(f"Anomaly found for {cid} ({prof.get('anonymized_name')} - {prof.get('current_title')}): {', '.join(reasons)}")
            
            if total % 20000 == 0:
                print(f"Processed {total} candidates...")
                
    print(f"\nTotal candidates processed: {total}")
    print(f"Total anomalies found: {len(anomalies)}")
    
    # Save anomalies to a file for reference
    with open(r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai\data\detected_anomalies.json", "w") as out:
        json.dump(anomalies, out, indent=2)

if __name__ == "__main__":
    inspect()
