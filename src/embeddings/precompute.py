import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import json
import gzip
import pickle
import time
from sentence_transformers import SentenceTransformer
from embedder import CandidateEmbedder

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

def precompute():
    base_dir = r"C:\Users\dell\.gemini\antigravity\scratch\talentgraph-ai"
    candidates_path = os.path.join(base_dir, "data", "candidates.jsonl")
    model_dir = os.path.join(base_dir, "models", "all-MiniLM-L6-v2")
    cache_path = os.path.join(base_dir, "data", "similarities_cache.pkl.gz")
    
    print("Step 1: Downloading and saving SentenceTransformer model locally...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    os.makedirs(model_dir, exist_ok=True)
    model.save(model_dir)
    print(f"Model saved to {model_dir}")
    
    embedder = CandidateEmbedder(model_name=model_dir)
    
    print("Step 2: Embedding the Job Description...")
    jd_embedding = embedder.embed_texts([JD_TEXT])[0]
    
    print("Step 3: Loading candidates and generating document strings...")
    candidate_ids = []
    docs = []
    
    start_time = time.time()
    count = 0
    with open(candidates_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            c = json.loads(line)
            candidate_ids.append(c.get("candidate_id"))
            docs.append(embedder.build_candidate_doc(c))
            count += 1
            if count % 20000 == 0:
                print(f"Loaded {count} candidates...")
                
    print(f"Loaded {len(docs)} candidates. Time taken: {time.time() - start_time:.2f}s")
    
    print("Step 4: Computing candidate embeddings (this may take a few minutes on CPU)...")
    start_time = time.time()
    
    # We do it in batches of 10000 to show progress
    batch_size = 10000
    similarities = {}
    
    for i in range(0, len(docs), batch_size):
        batch_docs = docs[i : i + batch_size]
        batch_ids = candidate_ids[i : i + batch_size]
        print(f"Embedding batch {i // batch_size + 1}/{len(docs) // batch_size + 1}...")
        batch_embeddings = embedder.embed_texts(batch_docs)
        batch_similarities = embedder.calculate_similarities(jd_embedding, batch_embeddings)
        
        for cid, sim in zip(batch_ids, batch_similarities):
            similarities[cid] = float(sim)
            
    print(f"Embeddings and similarities calculated. Time taken: {time.time() - start_time:.2f}s")
    
    print("Step 5: Saving similarities to compressed cache file...")
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with gzip.open(cache_path, "wb") as f:
        pickle.dump(similarities, f)
        
    print(f"Pre-computation complete! Cache saved to {cache_path} ({os.path.getsize(cache_path) / 1024 / 1024:.2f} MB)")

if __name__ == "__main__":
    precompute()
