import datetime
import math

class CandidateScorer:
    def __init__(self, weights=None):
        # Default weights from the challenge specifications
        self.weights = weights or {
            "semantic_alignment": 0.35,
            "career_trajectory": 0.20,
            "behavioral_indicators": 0.15,
            "platform_activity": 0.10,
            "skill_evolution": 0.10,
            "recruiter_judgment": 0.10
        }
        
    def score_trajectory(self, candidate):
        """
        Trajectory score represents:
        - Stability (average tenure)
        - Career growth (promotions)
        - Domain commitment (AI/ML ratio)
        """
        history = candidate.get("career_history", [])
        if not history:
            return 0.0
            
        # 1. Stability score: average job tenure. Target 3+ years (36 months) per job.
        durations = [h.get("duration_months", 0) for h in history]
        avg_tenure = sum(durations) / len(durations) if durations else 0
        stability_score = min(1.0, avg_tenure / 36.0)
        
        # JD: "Title chasers switching companies every 1.5 years (18 months) are not a fit."
        # If avg tenure is under 18 months, heavily penalize stability.
        if avg_tenure < 18.0:
            stability_score *= 0.5
            
        # 2. Career growth: Junior -> Senior -> Lead progression
        growth_score = 0.5  # Base score
        titles = [h.get("title", "").lower() for h in history]
        
        # Progression check (oldest to newest - history is usually ordered newest to oldest, so reverse it)
        ordered_titles = list(reversed(titles))
        tiers = []
        for t in ordered_titles:
            if any(w in t for w in ["lead", "principal", "staff", "head", "manager", "director"]):
                tiers.append(3)
            elif "senior" in t or "sr" in t:
                tiers.append(2)
            elif "junior" in t or "jr" in t or "intern" in t:
                tiers.append(0)
            else:
                tiers.append(1)
                
        # Check if there is upward progression
        if len(tiers) > 1:
            progressions = [tiers[i] - tiers[i-1] for i in range(1, len(tiers))]
            positive_steps = sum([1 for p in progressions if p > 0])
            growth_score = min(1.0, 0.5 + (positive_steps * 0.25))
            
        # 3. Domain commitment: portion of career in AI/ML
        ai_keywords = ["ai", "ml", "machine learning", "deep learning", "nlp", "computer vision", 
                       "embeddings", "retrieval", "search engineer", "recommend", "data scientist", "nlp engineer"]
        ai_months = 0
        total_months = 0
        for h in history:
            title = h.get("title", "").lower()
            desc = h.get("description", "").lower()
            dur = h.get("duration_months", 0)
            total_months += dur
            if any(k in title for k in ai_keywords) or any(k in desc for k in ai_keywords):
                ai_months += dur
                
        domain_commitment = ai_months / total_months if total_months > 0 else 0.0
        
        # Combine trajectory metrics
        return (stability_score * 0.4) + (growth_score * 0.3) + (domain_commitment * 0.3)

    def score_behavioral(self, candidate):
        """
        Behavioral Indicators:
        - GitHub activity score (0 to 100, -1 mapped to 0.1)
        - Connection count (log scaled)
        - Endorsements received (log scaled)
        """
        signals = candidate.get("redrob_signals", {})
        
        # 1. GitHub Score
        github_raw = signals.get("github_activity_score", -1)
        github_score = github_raw / 100.0 if github_raw >= 0 else 0.1
        
        # 2. Connections: log-scale, target 500+ connections
        connections = signals.get("connection_count", 0)
        connections_score = min(1.0, math.log(1 + connections) / math.log(501))
        
        # 3. Endorsements: log-scale, target 100+ endorsements
        endorsements = signals.get("endorsements_received", 0)
        endorsements_score = min(1.0, math.log(1 + endorsements) / math.log(101))
        
        return (github_score * 0.4) + (connections_score * 0.3) + (endorsements_score * 0.3)

    def score_activity(self, candidate):
        """
        Platform Activity:
        - Profile completeness
        - Recruiter response rate
        - Response speed
        - Last login recency
        """
        signals = candidate.get("redrob_signals", {})
        
        # 1. Completeness
        completeness = signals.get("profile_completeness_score", 0.0) / 100.0
        
        # 2. Recruiter response rate
        response_rate = signals.get("recruiter_response_rate", 0.0)
        
        # 3. Response speed (avg response time hours). Lower is better. Target <24 hours.
        resp_time = signals.get("avg_response_time_hours", 48.0)
        if resp_time <= 24.0:
            resp_time_score = 1.0
        elif resp_time >= 168.0: # 1 week
            resp_time_score = 0.0
        else:
            resp_time_score = 1.0 - ((resp_time - 24.0) / (168.0 - 24.0))
            
        # 4. Login recency (last active date).
        # We assume current evaluation date is June 30, 2026.
        last_active_str = signals.get("last_active_date", "2020-01-01")
        try:
            eval_date = datetime.date(2026, 6, 30)
            active_date = datetime.datetime.strptime(last_active_str, "%Y-%m-%d").date()
            days_inactive = (eval_date - active_date).days
            if days_inactive <= 30:
                recency_score = 1.0
            elif days_inactive >= 180: # 6 months
                recency_score = 0.1
            else:
                recency_score = 1.0 - 0.9 * ((days_inactive - 30) / 150)
        except Exception:
            recency_score = 0.5
            
        return (completeness * 0.2) + (response_rate * 0.4) + (resp_time_score * 0.2) + (recency_score * 0.2)

    def score_skills(self, candidate):
        """
        Skill Evolution:
        - Count of AI/ML skills
        - Verification scores (Redrob verified assessment scores)
        - Average duration and endorsements of skills
        """
        skills = candidate.get("skills", [])
        signals = candidate.get("redrob_signals", {})
        assessments = signals.get("skill_assessment_scores", {})
        
        if not skills:
            return 0.0
            
        ai_keywords = ["embeddings", "retrieval", "vector search", "nlp", "llm", "lora", "qlora", "pytorch",
                       "tensorflow", "machine learning", "deep learning", "reinforcement learning",
                       "transformers", "bert", "gpt", "rag", "fine-tuning", "search", "indexing"]
                       
        ai_count = 0
        prof_score_sum = 0
        duration_sum = 0
        endorsements_sum = 0
        
        prof_map = {"beginner": 0.25, "intermediate": 0.5, "advanced": 0.75, "expert": 1.0}
        
        for s in skills:
            name = s.get("name", "").lower()
            prof = s.get("proficiency", "beginner")
            dur = s.get("duration_months", 0)
            end = s.get("endorsements", 0)
            
            is_ai = any(k in name for k in ai_keywords)
            if is_ai:
                ai_count += 1
                
            prof_score_sum += prof_map.get(prof, 0.25)
            duration_sum += min(60, dur) # Cap at 5 years
            endorsements_sum += min(50, end) # Cap at 50
            
        # 1. AI skill variety
        ai_diversity_score = min(1.0, ai_count / 5.0)
        
        # 2. Avg skill strength
        avg_proficiency = prof_score_sum / len(skills)
        avg_duration_score = (duration_sum / len(skills)) / 60.0
        avg_endorsement_score = (endorsements_sum / len(skills)) / 50.0
        strength_score = (avg_proficiency * 0.4) + (avg_duration_score * 0.3) + (avg_endorsement_score * 0.3)
        
        # 3. Verified assessments
        assessment_score = 0.0
        if assessments:
            # Check if any target ML/AI assessments are completed
            ai_assessments = [v for k, v in assessments.items() if any(x in k.lower() for x in ai_keywords)]
            if ai_assessments:
                assessment_score = sum(ai_assessments) / len(ai_assessments) / 100.0
            else:
                # Average of whatever assessments they have completed
                assessment_score = sum(assessments.values()) / len(assessments) / 100.0
                
        return (ai_diversity_score * 0.3) + (strength_score * 0.4) + (assessment_score * 0.3)

    def score_recruiter_judgment(self, candidate):
        """
        LLM Recruiter Judgment (Local agent):
        - Disqualifies candidates at consulting firms (TCS, Infosys, etc.) in their ENTIRE career.
        - Check location alignment (relocation to Noida/Pune open, Tier-1 relocations).
        - Stated notice period (prefers < 30 days, buyout available).
        - Stated work mode match.
        """
        history = candidate.get("career_history", [])
        prof = candidate.get("profile", {})
        signals = candidate.get("redrob_signals", {})
        
        # 1. Consulting check: JD "People who have only worked at consulting firms in their entire career are not a fit."
        consulting_companies = ["tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini", "tata consultancy", "hcl", "tech mahindra"]
        has_product_exp = False
        has_consulting_exp = False
        
        for h in history:
            comp = h.get("company", "").lower()
            is_consulting = any(c in comp for c in consulting_companies)
            if is_consulting:
                has_consulting_exp = True
            else:
                has_product_exp = True
                
        consulting_disqualify = False
        if has_consulting_exp and not has_product_exp:
            consulting_disqualify = True
            
        recruiter_score = 1.0
        if consulting_disqualify:
            recruiter_score *= 0.1 # Heavy penalty for consulting-only
            
        # 2. Location Alignment
        # Noida/Pune, relocations welcome, outside India case-by-case (no visa sponsor)
        country = prof.get("country", "").lower()
        location = prof.get("location", "").lower()
        willing_relocate = signals.get("willing_to_relocate", False)
        
        loc_score = 0.5
        if "noida" in location or "pune" in location:
            loc_score = 1.0
        elif country == "india" and (any(c in location for c in ["hyderabad", "mumbai", "delhi", "gurgaon", "bangalore", "bengaluru", "noida", "pune"])):
            loc_score = 0.9 if willing_relocate else 0.6
        elif country == "india":
            loc_score = 0.8 if willing_relocate else 0.4
        else: # Outside India
            loc_score = 0.3 if willing_relocate else 0.1
            
        # 3. Notice Period preference
        notice = signals.get("notice_period_days", 90)
        if notice <= 30:
            notice_score = 1.0
        elif notice <= 60:
            notice_score = 0.7
        elif notice <= 90:
            notice_score = 0.4
        else:
            notice_score = 0.1
            
        # 4. Work Mode match
        work_mode = signals.get("preferred_work_mode", "hybrid").lower()
        if work_mode in ["hybrid", "flexible"]:
            work_mode_score = 1.0
        elif work_mode == "remote":
            work_mode_score = 0.8  # They prefer hybrid office presence
        else: # Onsite only
            work_mode_score = 0.9
            
        return recruiter_score * ((loc_score * 0.4) + (notice_score * 0.4) + (work_mode_score * 0.2))

    def calculate_final_score(self, candidate, semantic_similarity):
        """
        Combines all six sub-scores using the configured weights.
        Applies multipliers for availability (open to work, response rate).
        """
        # If candidate is a honeypot, return 0 immediately.
        if candidate.get("is_honeypot", False):
            return 0.0
            
        traj_score = self.score_trajectory(candidate)
        beh_score = self.score_behavioral(candidate)
        act_score = self.score_activity(candidate)
        skill_score = self.score_skills(candidate)
        rec_score = self.score_recruiter_judgment(candidate)
        
        scores = {
            "semantic_alignment": semantic_similarity,
            "career_trajectory": traj_score,
            "behavioral_indicators": beh_score,
            "platform_activity": act_score,
            "skill_evolution": skill_score,
            "recruiter_judgment": rec_score
        }
        
        final_score = 0.0
        for component, weight in self.weights.items():
            final_score += scores[component] * weight
            
        # Availability adjustment (multiplier)
        # Stated in JD: "A perfect candidate who hasn't logged in for 6 months and has 5% response rate is not actually available."
        signals = candidate.get("redrob_signals", {})
        open_to_work = signals.get("open_to_work_flag", False)
        response_rate = signals.get("recruiter_response_rate", 0.5)
        
        availability_multiplier = 1.0
        if open_to_work:
            availability_multiplier *= 1.05 # 5% boost for active candidates
            
        if response_rate < 0.2:
            availability_multiplier *= 0.85 # Penalize unresponsive candidates
            
        final_score *= availability_multiplier
        
        # Store individual component scores on the candidate object
        candidate["scores"] = scores
        candidate["final_score"] = min(1.0, final_score)
        
        return candidate["final_score"]
