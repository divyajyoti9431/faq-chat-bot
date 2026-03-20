"""
RAG Retriever: Loads FAQ data, computes OpenAI embeddings, and retrieves
the most relevant Q&A pairs for a given user query via cosine similarity.
"""

import json
import os
import numpy as np
from openai import OpenAI

EMBEDDING_MODEL = "text-embedding-3-small"
TOP_K = 5               # Number of FAQ chunks to retrieve
SIMILARITY_THRESHOLD = 0.35  # Min score to be considered relevant


class FAQRetriever:
    def __init__(self, faq_path: str, client: OpenAI):
        self.client = client
        self.faqs: list[dict] = []
        self.embeddings: np.ndarray | None = None
        self._load_and_index(faq_path)

    # ------------------------------------------------------------------
    # Indexing
    # ------------------------------------------------------------------

    def _load_and_index(self, faq_path: str):
        """Load FAQ JSON and pre-compute embeddings for all Q&A pairs."""
        with open(faq_path, "r", encoding="utf-8") as f:
            self.faqs = json.load(f)

        # Build text chunks: combine Q + A so retrieval matches on both
        texts = [
            f"Question: {item['question']}\nAnswer: {item['answer']}"
            for item in self.faqs
        ]

        print(f"[Retriever] Indexing {len(texts)} FAQ entries …")
        self.embeddings = self._embed_batch(texts)
        print("[Retriever] Indexing complete.")

    def _embed_batch(self, texts: list[str]) -> np.ndarray:
        """Call OpenAI Embeddings API and return a 2-D numpy array."""
        response = self.client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=texts,
        )
        vectors = [item.embedding for item in response.data]
        return np.array(vectors, dtype=np.float32)

    def _embed_query(self, query: str) -> np.ndarray:
        response = self.client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=[query],
        )
        return np.array(response.data[0].embedding, dtype=np.float32)

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    @staticmethod
    def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between a query vector and a matrix."""
        a_norm = a / (np.linalg.norm(a) + 1e-10)
        b_norm = b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-10)
        return b_norm @ a_norm

    def retrieve(self, query: str) -> list[dict]:
        """
        Return up to TOP_K FAQ items most relevant to the query.
        Each item has keys: question, answer, score.
        Returns an empty list if nothing is above SIMILARITY_THRESHOLD.
        """
        query_vec = self._embed_query(query)
        scores = self._cosine_similarity(query_vec, self.embeddings)

        # Sort descending
        ranked = np.argsort(scores)[::-1][:TOP_K]

        results = []
        for idx in ranked:
            score = float(scores[idx])
            if score >= SIMILARITY_THRESHOLD:
                results.append({
                    "question": self.faqs[idx]["question"],
                    "answer":   self.faqs[idx]["answer"],
                    "score":    round(score, 4),
                })

        return results
