import json
from collections import Counter
import os

def profile_sample():
    sample_path = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai\data\sample_candidates.json"
    with open(sample_path, "r", encoding="utf-8") as f:
        candidates = json.load(f)
        
    print(f"Total candidates in sample: {len(candidates)}")
    
    # Profile basic properties
    experience_years = []
    current_titles = []
    locations = []
    countries = []
    current_industries = []
    company_sizes = []
    
    skills_count = []
    all_skills = []
    history_lengths = []
    education_lengths = []
    education_tiers = []
    
    for c in candidates:
        prof = c.get("profile", {})
        experience_years.append(prof.get("years_of_experience", 0))
        current_titles.append(prof.get("current_title", ""))
        locations.append(prof.get("location", ""))
        countries.append(prof.get("country", ""))
        current_industries.append(prof.get("current_industry", ""))
        company_sizes.append(prof.get("current_company_size", ""))
        
        hist = c.get("career_history", [])
        history_lengths.append(len(hist))
        
        edu = c.get("education", [])
        education_lengths.append(len(edu))
        for e in edu:
            education_tiers.append(e.get("tier", "unknown"))
            
        sk = c.get("skills", [])
        skills_count.append(len(sk))
        for s in sk:
            all_skills.append(s.get("name", ""))
            
    print("\n--- Profile Summary ---")
    print(f"Years of Experience - Min: {min(experience_years)}, Max: {max(experience_years)}, Mean: {sum(experience_years)/len(experience_years):.2f}")
    print(f"Unique Titles: {len(set(current_titles))}")
    print("Top 10 Titles:", Counter(current_titles).most_common(10))
    print("Top 5 Locations:", Counter(locations).most_common(5))
    print("Top 5 Countries:", Counter(countries).most_common(5))
    print("Top 5 Industries:", Counter(current_industries).most_common(5))
    print("Company Sizes:", Counter(company_sizes))
    
    print("\n--- Career History ---")
    print(f"Avg jobs per candidate: {sum(history_lengths)/len(history_lengths):.2f}")
    
    print("\n--- Education ---")
    print(f"Avg degrees per candidate: {sum(education_lengths)/len(education_lengths):.2f}")
    print("Education Tiers:", Counter(education_tiers))
    
    print("\n--- Skills ---")
    print(f"Avg skills per candidate: {sum(skills_count)/len(skills_count):.2f}")
    print(f"Total unique skills: {len(set(all_skills))}")
    print("Top 10 Skills:", Counter(all_skills).most_common(10))
    
    # Profile redrob signals
    signals_list = [c.get("redrob_signals", {}) for c in candidates]
    if signals_list:
        sample_sig = signals_list[0]
        print("\n--- Redrob Signals ---")
        print(f"Number of signals: {len(sample_sig)}")
        for key in list(sample_sig.keys())[:10]:
            print(f"  {key}: {type(sample_sig[key]).__name__} (example: {sample_sig[key]})")

if __name__ == "__main__":
    profile_sample()
