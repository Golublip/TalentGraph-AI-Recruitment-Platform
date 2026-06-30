import json
import collections

# Define release limits (in months from mid-2026, assuming current year is 2026)
# Current time is 2026-06-30.
# LangChain: Oct 2022 -> ~44 months max
# LoRA: Jun 2021 -> ~60 months max
# Llama 3: Apr 2024 -> ~26 months max
# Llama 2: Jul 2023 -> ~35 months max
# ChatGPT: Nov 2022 -> ~43 months max
# Mamba: Dec 2023 -> ~30 months max
# Gemini: Dec 2023 -> ~30 months max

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
    "cohere": 60
}

def check_tech_durations():
    candidates_path = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai\data\candidates.jsonl"
    total = 0
    anomalies = 0
    skills_found = collections.default_counter = collections.Counter()
    
    with open(candidates_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            total += 1
            c = json.loads(line)
            cid = c.get("candidate_id")
            skills = c.get("skills", [])
            
            reasons = []
            for s in skills:
                name = s.get("name", "").lower()
                dur = s.get("duration_months", 0)
                
                # Check for exact matches or prefix matches in our tech limits
                for tech, max_dur in TECH_LIMITS.items():
                    if tech in name and dur > max_dur:
                        reasons.append(f"Skill '{s['name']}' has duration {dur} months (max possible {max_dur})")
            
            if reasons:
                anomalies += 1
                if anomalies < 20:
                    print(f"Honeypots/Anomaly: Candidate {cid} ({c['profile']['anonymized_name']} - {c['profile']['current_title']}):")
                    for r in reasons:
                        print(f"  - {r}")
                        
    print(f"\nTotal candidates processed: {total}")
    print(f"Total technology duration anomalies found: {anomalies}")

if __name__ == "__main__":
    check_tech_durations()
