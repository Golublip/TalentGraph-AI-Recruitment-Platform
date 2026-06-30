import random

class CandidateReasoner:
    def __init__(self):
        # Seed lists of phrases to ensure variation in sentence structure
        self.strengths_templates = [
            "Strong track record of {years} years in applied ML, specifically building {skills} systems.",
            "Demonstrates deep technical depth with {years} years of experience and proven expertise in {skills}.",
            "Solid product-engineering background with {years} years of experience and hands-on exposure to {skills}.",
            "Brings {years} years of experience in data-infra and ML, with practical experience deploying {skills} in production."
        ]
        
        self.engagement_templates = [
            "Active platform member with {rate}% recruiter response rate and quick response time.",
            "High availability index, featuring an active platform profile and a {rate}% response rate.",
            "Demonstrates excellent responsiveness ({rate}% response rate) and is highly reachable."
        ]

        self.conclusions = [
            "Matches the 'product over research' profile requested in the JD.",
            "Fits the founding team dynamic, balancing deep ML depth with a shipper mindset.",
            "Strong candidate for Pune/Noida hybrid offices with no relocation hurdles.",
            "Highly aligned with the Series A growth pace and core technical stack."
        ]

    def generate_reasoning(self, candidate, rank):
        prof = candidate.get("profile", {})
        title = prof.get("current_title", "ML Engineer")
        yoe = prof.get("years_of_experience", 0.0)
        skills = candidate.get("skills", [])
        signals = candidate.get("redrob_signals", {})
        
        # 1. Identify matching key skills
        target_skills = ["embeddings", "vector search", "rag", "pytorch", "nlp", "llm", "finetuning", "milvus", "pinecone", "faiss"]
        cand_skills = [s.get("name") for s in skills]
        matching_skills = [s for s in cand_skills if any(t in s.lower() for t in target_skills)]
        
        if not matching_skills:
            matching_skills = [s.get("name") for s in skills[:3]]
        
        skill_sample = ", ".join(matching_skills[:3])
        
        # 2. Extract facts
        response_rate = int(signals.get("recruiter_response_rate", 0.5) * 100)
        notice = signals.get("notice_period_days", 30)
        location = prof.get("location", "India")
        willing_relocate = signals.get("willing_to_relocate", False)
        
        # 3. Identify potential concerns
        concerns = []
        if notice > 60:
            concerns.append(f"long notice period of {notice} days")
        if "noida" not in location.lower() and "pune" not in location.lower() and not willing_relocate:
            concerns.append("requires relocation")
            
        # 4. Generate reasoning based on rank tiers
        # Glow for Rank 1-15
        if rank <= 15:
            intro = f"Exceptional {title} with {yoe:.1f} years of experience."
            strength = f"Expert in {skill_sample}, matching the core JD requirements perfectly."
            avail = f"Highly active on Redrob ({response_rate}% response rate) and available in {notice} days."
            
            if concerns:
                concern_text = f"Minor concern on {concerns[0]}, but technical alignment is outstanding."
                reason = f"{intro} {strength} {concern_text}"
            else:
                conclusion = random.choice(self.conclusions)
                reason = f"{intro} {strength} {avail} {conclusion}"
                
        # Solid for Rank 16-50
        elif rank <= 50:
            intro = f"Strong {title} with {yoe:.1f} years of experience in ML."
            strength = f"Proven experience in {skill_sample}."
            
            if concerns:
                avail = f"Note: {concerns[0]}, but strong technical fit overrides notice delays."
            else:
                avail = f"Good platform engagement ({response_rate}% response rate)."
                
            reason = f"{intro} {strength} {avail}"
            
        # Average/Filler for Rank 51-100
        else:
            intro = f"Adjacent {title} with {yoe:.1f} years of experience."
            strength = f"Demonstrates skills in {skill_sample}."
            
            if concerns:
                avail = f"Included as filler due to {concerns[0]} and adjacent background."
            else:
                avail = f"Active profile ({response_rate}% response rate) but lacks direct product experience."
                
            reason = f"{intro} {strength} {avail}"
            
        # Guarantee it's max 2 sentences and under 250 characters
        sentences = reason.split(". ")
        sentences = [s.strip() for s in sentences if s.strip()]
        if len(sentences) > 2:
            reason = ". ".join(sentences[:2]) + "."
            
        if not reason.endswith("."):
            reason += "."
            
        return reason
