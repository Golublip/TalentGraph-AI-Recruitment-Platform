import unittest
import os
import sys
import tempfile
import json
import csv

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__))))

from src.ingestion.parser import parse_candidate, detect_honeypot
from src.ranking.scorer import CandidateScorer
from src.agents.reasoner import CandidateReasoner

class TestTalentGraphRanker(unittest.TestCase):
    def setUp(self):
        # A valid candidate profile mock
        self.valid_candidate = {
            "candidate_id": "CAND_1111111",
            "profile": {
                "anonymized_name": "Aarav Sharma",
                "headline": "Senior AI Engineer",
                "summary": "5 years building search systems and embeddings.",
                "location": "Pune",
                "country": "India",
                "years_of_experience": 5.0,
                "current_title": "AI Engineer",
                "current_company": "Startup A",
                "current_company_size": "11-50",
                "current_industry": "Software"
            },
            "career_history": [
                {
                    "company": "Startup A",
                    "title": "AI Engineer",
                    "start_date": "2023-01-01",
                    "end_date": None,
                    "duration_months": 42,
                    "is_current": True,
                    "industry": "Software",
                    "company_size": "11-50",
                    "description": "Built search indexing and embedding retrieval."
                }
            ],
            "education": [
                {
                    "institution": "IIT Madras",
                    "degree": "B.Tech",
                    "field_of_study": "Computer Science",
                    "start_year": 2018,
                    "end_year": 2022,
                    "tier": "tier_1"
                }
            ],
            "skills": [
                {
                    "name": "Python",
                    "proficiency": "expert",
                    "endorsements": 15,
                    "duration_months": 60
                },
                {
                    "name": "Embeddings",
                    "proficiency": "advanced",
                    "endorsements": 10,
                    "duration_months": 36
                }
            ],
            "redrob_signals": {
                "profile_completeness_score": 90.0,
                "signup_date": "2022-01-01",
                "last_active_date": "2026-06-28",
                "open_to_work_flag": True,
                "profile_views_received_30d": 12,
                "applications_submitted_30d": 3,
                "recruiter_response_rate": 0.85,
                "avg_response_time_hours": 12.0,
                "skill_assessment_scores": {"Python": 85.0},
                "connection_count": 250,
                "endorsements_received": 25,
                "notice_period_days": 15,
                "expected_salary_range_inr_lpa": {"min": 18.0, "max": 24.0},
                "preferred_work_mode": "hybrid",
                "willing_to_relocate": True,
                "github_activity_score": 75.0,
                "search_appearance_30d": 50,
                "saved_by_recruiters_30d": 8,
                "interview_completion_rate": 0.95,
                "offer_acceptance_rate": 0.8,
                "verified_email": True,
                "verified_phone": True,
                "linkedin_connected": True
            }
        }
        
        # A honeypot candidate profile mock (impossible tech age: 80 months experience on Llama 3)
        self.honeypot_candidate = {
            "candidate_id": "CAND_9999999",
            "profile": {
                "anonymized_name": "Trap Candidate",
                "headline": "Honeypot",
                "summary": "10 years on LangChain.",
                "location": "Delhi",
                "country": "India",
                "years_of_experience": 2.0,
                "current_title": "Software Engineer",
                "current_company": "Company B",
                "current_company_size": "11-50",
                "current_industry": "Software"
            },
            "career_history": [],
            "education": [],
            "skills": [
                {
                    "name": "Llama 3",
                    "proficiency": "expert",
                    "endorsements": 100,
                    "duration_months": 80 # Llama 3 was released in 2024, impossible to have 80 months in 2026
                }
            ],
            "redrob_signals": {}
        }

    def test_parser_detects_honeypot(self):
        is_hp_valid, reasons_valid = detect_honeypot(self.valid_candidate)
        self.assertFalse(is_hp_valid)
        self.assertEqual(len(reasons_valid), 0)
        
        is_hp_trap, reasons_trap = detect_honeypot(self.honeypot_candidate)
        self.assertTrue(is_hp_trap)
        self.assertIn("Llama 3", reasons_trap[0])

    def test_scorer_scores_components(self):
        scorer = CandidateScorer()
        
        # Test individual sub-scorers
        traj_score = scorer.score_trajectory(self.valid_candidate)
        self.assertGreater(traj_score, 0.0)
        self.assertLessEqual(traj_score, 1.0)
        
        beh_score = scorer.score_behavioral(self.valid_candidate)
        self.assertGreater(beh_score, 0.0)
        
        act_score = scorer.score_activity(self.valid_candidate)
        self.assertGreater(act_score, 0.0)
        
        skill_score = scorer.score_skills(self.valid_candidate)
        self.assertGreater(skill_score, 0.0)
        
        rec_score = scorer.score_recruiter_judgment(self.valid_candidate)
        self.assertGreater(rec_score, 0.0)
        
        # Test final scoring
        final_score = scorer.calculate_final_score(self.valid_candidate, 0.8)
        self.assertGreater(final_score, 0.0)
        self.assertLessEqual(final_score, 1.0)
        
        # Honeypots must receive a final score of 0
        self.valid_candidate["is_honeypot"] = True
        hp_final_score = scorer.calculate_final_score(self.valid_candidate, 0.8)
        self.assertEqual(hp_final_score, 0.0)

    def test_reasoner_generates_explanations(self):
        reasoner = CandidateReasoner()
        
        # Rank 1 reasoning (glowing)
        reason_high = reasoner.generate_reasoning(self.valid_candidate, 1)
        self.assertTrue(len(reason_high) > 10)
        self.assertIn("Aarav Sharma", self.valid_candidate["profile"]["anonymized_name"])
        
        # Rank 90 reasoning (filler/critical)
        reason_low = reasoner.generate_reasoning(self.valid_candidate, 90)
        self.assertTrue(len(reason_low) > 10)

if __name__ == "__main__":
    unittest.main()
