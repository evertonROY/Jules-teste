import json
import os
from typing import List
from app.models import Precedent
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# Path to the mock data
DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/mock_precedents.json")

class SearchEngine:
    def __init__(self):
        self.precedents: List[Precedent] = []
        self.model = None
        self.index = None
        self.is_ready = False

    def load_data(self):
        """Loads precedents from the mock JSON file."""
        if not os.path.exists(DATA_PATH):
            raise FileNotFoundError(f"Data file not found at {DATA_PATH}")

        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.precedents = [Precedent(**item) for item in data]
        print(f"Loaded {len(self.precedents)} precedents.")

    def build_index(self):
        """Generates embeddings and builds the FAISS index."""
        print("Loading embedding model (this may take a moment)...")
        # Use a multilingual model good for Portuguese
        self.model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

        texts = [p.tese + " " + p.summary for p in self.precedents]
        embeddings = self.model.encode(texts)

        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension) # Inner Product (cosine similarity if normalized)
        self.index.add(embeddings)

        self.is_ready = True
        print("Index built successfully.")

    def search(self, query: str, k: int = 3):
        if not self.is_ready:
            raise RuntimeError("Search engine is not initialized.")

        query_vector = self.model.encode([query])
        faiss.normalize_L2(query_vector)

        distances, indices = self.index.search(query_vector, k)

        results = []
        for i, idx in enumerate(indices[0]):
            if idx < 0: continue # Should not happen if k <= len(data)
            score = float(distances[0][i])
            precedent = self.precedents[idx]
            results.append((precedent, score))

        return results

# Singleton instance
engine = SearchEngine()
