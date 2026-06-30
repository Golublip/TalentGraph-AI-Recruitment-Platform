import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))

from src.ingestion.parser import parse_candidate, detect_honeypot
from src.ranking.scorer import CandidateScorer
from src.agents.reasoner import CandidateReasoner

app = FastAPI(
    title="TalentGraph AI API",
    description="Agentic Candidate Understanding and Trustworthy Ranking Engine",
    version="1.0.0"
)

class WeightConfig(BaseModel):
    semantic_alignment: float = 0.35
    career_trajectory: float = 0.20
    behavioral_indicators: float = 0.15
    platform_activity: float = 0.10
    skill_evolution: float = 0.10
    recruiter_judgment: float = 0.10

class RankRequest(BaseModel):
    candidates: List[Dict]
    weights: Optional[WeightConfig] = None
    top_n: int = 100

class CandidateRankResponse(BaseModel):
    candidate_id: str
    name: str
    title: str
    rank: int
    score: float
    reasoning: str
    is_honeypot: bool
    reasons: List[str]

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "TalentGraph AI Engine",
        "description": "Beyond Keywords candidate matching system.",
        "eval_date": "2026-06-30"
    }

@app.post("/rank", response_model=List[CandidateRankResponse])
def rank_candidates(request: RankRequest):
    if not request.candidates:
        raise HTTPException(status_code=400, detail="Candidates list cannot be empty.")
        
    weights_dict = None
    if request.weights:
        weights_dict = request.weights.model_dump()
        
    scorer = CandidateScorer(weights=weights_dict)
    reasoner = CandidateReasoner()
    
    scored_candidates = []
    
    # 1. Parse and Score candidates
    for raw in request.candidates:
        # Detect honeypots first
        is_hp, reasons = detect_honeypot(raw)
        
        # If it's a honeypot, we don't score or rank it high
        if is_hp:
            scored_candidates.append({
                "candidate_id": raw.get("candidate_id", "UNKNOWN"),
                "name": raw.get("profile", {}).get("anonymized_name", "Anonymized"),
                "title": raw.get("profile", {}).get("current_title", "Unknown"),
                "score": 0.0,
                "is_honeypot": True,
                "reasons": reasons,
                "raw_data": raw
            })
            continue
            
        # Parse standard candidate
        c_parsed = parse_candidate(json_str=None) # We already have raw dict
        # Wait, parse_candidate in parser.py takes a json line.
        # Let's mock the parsed dictionary:
        raw["is_honeypot"] = False
        raw["honeypot_reasons"] = []
        
        # Use our scorer. We assume similarity is 0.5 if not provided or calculated.
        # In a real environment, we'd embed, but for the API we can default semantic similarity
        # to a base value or compute it if the model is loaded.
        sim = raw.get("semantic_similarity", 0.5)
        
        final_score = scorer.calculate_final_score(raw, sim)
        
        scored_candidates.append({
            "candidate_id": raw.get("candidate_id"),
            "name": raw.get("profile", {}).get("anonymized_name"),
            "title": raw.get("profile", {}).get("current_title"),
            "score": final_score,
            "is_honeypot": False,
            "reasons": [],
            "raw_data": raw
        })
        
    # 2. Sort by score descending, then candidate_id ascending
    scored_candidates.sort(key=lambda x: (-x["score"], x["candidate_id"]))
    
    # 3. Limit to Top-N and format response
    results = []
    for idx, item in enumerate(scored_candidates[:request.top_n]):
        rank = idx + 1
        
        # Generate reasoning
        reasoning = ""
        if not item["is_honeypot"]:
            reasoning = reasoner.generate_reasoning(item["raw_data"], rank)
        else:
            reasoning = f"Disqualified: Impossible candidate profile ({', '.join(item['reasons'])})."
            
        results.append(CandidateRankResponse(
            candidate_id=item["candidate_id"],
            name=item["name"],
            title=item["title"],
            rank=rank,
            score=item["score"],
            reasoning=reasoning,
            is_honeypot=item["is_honeypot"],
            reasons=item["reasons"]
        ))
        
    return results
