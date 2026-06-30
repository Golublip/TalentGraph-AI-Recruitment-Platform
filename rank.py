import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import argparse
import gzip
import pickle
import csv
import time
import sys

# Add src to the path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from ingestion.parser import parse_candidate
from ranking.scorer import CandidateScorer
from agents.reasoner import CandidateReasoner
from embeddings.embedder import CandidateEmbedder

JD_TEXT = """
Senior AI Engineer — Founding Team
Company: Redrob AI (Series A AI-native talent intelligence platform)
Location: Pune/Noida, India (Hybrid — flexible cadence) | Open to relocation candidates from Tier-1 Indian cities
Experience Required: 5–9 years
Deep technical depth in modern ML systems — embeddings, retrieval, ranking, LLMs, fine-tuning.
Production experience with embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings, BGE, E5, or similar) deployed to real users.
Production experience with vector databases or hybrid search infrastructure — Pinecone, Weaviate, Qdrant, Milvus, OpenSearch, Elasticsearch, FAISS, or something similar.
Strong Python. Yes really, we care about code quality.
Hands-on experience designing evaluation frameworks for ranking systems — NDCG, MRR, MAP, offline-to-online correlation, A/B test interpretation.
LLM fine-tuning experience (LoRA, QLoRA, PEFT)
Experience with learning-to-rank models (XGBoost-based or neural)
Prior exposure to HR-tech, recruiting tech, or marketplace products
Background in distributed systems or large-scale inference optimization
Open-source contributions in the AI/ML space
"""

def main():
    parser = argparse.ArgumentParser(description="TalentGraph AI Ranker CLI")
    parser.add_argument("--candidates", type=str, default="./data/candidates.jsonl", help="Path to candidates.jsonl file")
    parser.add_argument("--out", type=str, default="./submission/team_talentgraph.csv", help="Path to write ranked candidates CSV")
    parser.add_argument("--cache", type=str, default="./data/similarities_cache.pkl.gz", help="Path to precomputed similarity cache")
    parser.add_argument("--model-dir", type=str, default="./models/all-MiniLM-L6-v2", help="Path to local SentenceTransformer model weights")
    args = parser.parse_args()
    
    start_time = time.time()
    print("====================================================")
    print("TalentGraph AI: Beyond Keywords Candidate Ranker")
    print("====================================================")
    
    # 1. Check if cache file exists
    similarities_cache = {}
    if os.path.exists(args.cache):
        print(f"Loading precomputed similarities from {args.cache}...")
        try:
            with gzip.open(args.cache, "rb") as f:
                similarities_cache = pickle.load(f)
            print(f"Successfully loaded {len(similarities_cache)} cached similarities.")
        except Exception as e:
            print(f"Warning: Failed to load cache: {e}. Will compute on the fly.")
            
    # 2. Ingestion & L1 Filter
    print("Parsing candidates and applying L1 Filter (disqualifying honeypots/non-technical traps)...")
    candidates = []
    skipped_honeypots = 0
    skipped_non_technical = 0
    total_parsed = 0
    
    # Non-technical keyword stuffing titles list
    non_tech_titles = ["marketing manager", "hr manager", "content writer", "graphic designer", 
                       "accountant", "customer support", "civil engineer", "sales executive", "operations manager"]
    
    # Core technical keywords to check in case a non-tech person transitioned
    tech_keywords = ["ai", "ml", "machine learning", "deep learning", "nlp", "computer vision", 
                     "embeddings", "retrieval", "search", "recommend", "data scientist", "pytorch"]
                     
    with open(args.candidates, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            total_parsed += 1
            c = parse_candidate(line)
            cid = c.get("candidate_id")
            
            # Skip honeypots immediately
            if c.get("is_honeypot", False):
                skipped_honeypots += 1
                continue
                
            # Title stuffer trap check
            title = c.get("profile", {}).get("current_title", "").lower()
            summary = c.get("profile", {}).get("summary", "").lower()
            headline = c.get("profile", {}).get("headline", "").lower()
            
            is_non_tech = any(t in title for t in non_tech_titles)
            has_tech_exposure = any(k in title or k in summary or k in headline for k in tech_keywords)
            
            if is_non_tech and not has_tech_exposure:
                skipped_non_technical += 1
                continue
                
            candidates.append(c)
            
    print(f"Parsed: {total_parsed} | Skips: {skipped_honeypots} honeypots, {skipped_non_technical} non-technical.")
    print(f"L1 filter passed candidates: {len(candidates)}")
    
    # 3. L2 Semantic Embeddings
    print("Computing L2 Semantic Similarities...")
    embedder = None
    jd_embedding = None
    
    # Separate candidates that are in cache from those that are not
    cached_count = 0
    uncached_candidates = []
    
    for c in candidates:
        cid = c.get("candidate_id")
        if cid in similarities_cache:
            c["semantic_similarity"] = similarities_cache[cid]
            cached_count += 1
        else:
            uncached_candidates.append(c)
            
    print(f"Found cached similarities for {cached_count} candidates.")
    
    if uncached_candidates:
        # If cache is missing, apply a tight L1 filter to the uncached candidates
        # to ensure CPU-only embeddings run in seconds.
        print(f"Applying tight L1 filter on {len(uncached_candidates)} uncached candidates to fit CPU budget...")
        tight_candidates = []
        for c in uncached_candidates:
            prof = c.get("profile", {})
            yoe = prof.get("years_of_experience", 0.0)
            title = prof.get("current_title", "").lower()
            skills = [s.get("name", "").lower() for s in c.get("skills", [])]
            
            # Stated experience check (Senior role, JD requires 5-9 years, so keep >= 5.0)
            if yoe < 5.0:
                continue
                
            # Technical title check (only specific ML/AI/Search/Data Science titles)
            tech_title_keywords = ["ai", "ml", "machine learning", "deep learning", "nlp", 
                                   "computer vision", "data scientist", "search", "retrieval", "recommend"]
            if not any(k in title for k in tech_title_keywords):
                continue
                
            # Core skill check (must have specific ML engineering skills)
            technical_skill_keywords = ["python", "embeddings", "vector search", "rag", "pytorch", 
                                         "transformers", "fine-tuning", "llm", "lora", "qlora", "milvus", "pinecone", "faiss"]
            if not any(any(k in s for k in technical_skill_keywords) for s in skills):
                continue
                
            tight_candidates.append(c)
            
        print(f"Tight L1 filter reduced uncached candidates to: {len(tight_candidates)}")
        uncached_candidates = tight_candidates
        
        # Keep only cached candidates and the tight subset of uncached candidates
        candidates = [c for c in candidates if c.get("candidate_id") in similarities_cache] + uncached_candidates
        
        print(f"Total candidates to evaluate (cached + tight uncached): {len(candidates)}")
        print(f"Computing embeddings on the fly for {len(uncached_candidates)} uncached candidates...")
        # Check if local model directory exists
        model_path = args.model_dir if os.path.exists(args.model_dir) else "all-MiniLM-L6-v2"
        try:
            embedder = CandidateEmbedder(model_name=model_path)
            jd_embedding = embedder.embed_texts([JD_TEXT])[0]
            
            uncached_docs = [embedder.build_candidate_doc(c) for c in uncached_candidates]
            uncached_embeddings = embedder.embed_texts(uncached_docs)
            uncached_similarities = embedder.calculate_similarities(jd_embedding, uncached_embeddings)
            
            for c, sim in zip(uncached_candidates, uncached_similarities):
                c["semantic_similarity"] = float(sim)
        except Exception as e:
            print(f"Error computing embeddings: {e}. Defaulting similarity to 0.0.")
            for c in uncached_candidates:
                c["semantic_similarity"] = 0.0
                
    # 4. Multi-dimensional Scoring
    print("Calculating final combined scores...")
    scorer = CandidateScorer()
    for c in candidates:
        scorer.calculate_final_score(c, c["semantic_similarity"])
        
    # 5. Sorting and Tie-breaking
    # Primary sort: final_score descending (rounded to 4 decimals to match output formatting)
    # Tie break: candidate_id ascending (alphabetical order check from validate_submission.py)
    candidates.sort(key=lambda x: (-round(x["final_score"], 4), x["candidate_id"]))
    
    # 6. Extract Top 100
    top_100 = candidates[:100]
    print(f"Ranking complete. Assigned ranks to top {len(top_100)} candidates.")
    
    # 7. Generate Recruiter Reasoning
    print("Generating recruiter explanations for top 100...")
    reasoner = CandidateReasoner()
    
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        
        for idx, c in enumerate(top_100):
            rank = idx + 1
            reasoning = reasoner.generate_reasoning(c, rank)
            writer.writerow([
                c["candidate_id"],
                rank,
                f"{c['final_score']:.4f}",
                reasoning
            ])
            
    print(f"Results successfully saved to: {args.out}")
    print(f"Total execution time: {time.time() - start_time:.2f}s")
    print("====================================================")

if __name__ == "__main__":
    main()
