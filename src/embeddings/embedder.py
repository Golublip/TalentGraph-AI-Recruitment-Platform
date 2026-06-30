import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer

class CandidateEmbedder:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            # Lazy loading of model so that it doesn't slow down rule-based runs if not needed
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def build_candidate_doc(self, candidate):
        """
        Creates a structured plain-text representation of a candidate for embedding.
        """
        prof = candidate.get("profile", {})
        title = prof.get("current_title", "")
        summary = prof.get("summary", "")
        skills = ", ".join([s.get("name", "") for s in candidate.get("skills", [])])
        
        history_parts = []
        for h in candidate.get("career_history", []):
            history_parts.append(f"Role: {h.get('title')} at {h.get('company')}. Description: {h.get('description')}")
        history_text = "; ".join(history_parts)
        
        doc = f"Professional Title: {title}. Summary: {summary}. Skills: {skills}. Career History: {history_text}"
        return doc

    def embed_texts(self, texts):
        return self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True)

    def calculate_similarities(self, query_embedding, candidate_embeddings):
        # Normalize vectors for cosine similarity
        query_norm = query_embedding / np.linalg.norm(query_embedding)
        cand_norms = candidate_embeddings / np.linalg.norm(candidate_embeddings, axis=1, keepdims=True)
        return np.dot(cand_norms, query_norm)

    def save_embeddings_cache(self, candidate_ids, embeddings, filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            pickle.dump({"ids": candidate_ids, "embeddings": embeddings}, f)

    def load_embeddings_cache(self, filepath):
        if not os.path.exists(filepath):
            return None
        with open(filepath, "rb") as f:
            return pickle.load(f)
