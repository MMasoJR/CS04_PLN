"""
indexer.py
Sprint 4 - Pipeline RAG: gera embeddings dos chunks e indexa em FAISS.
"""

import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.rag.chunking import Chunk

DEFAULT_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


class VectorIndex:
    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model = SentenceTransformer(model_name)
        self.index: faiss.Index | None = None
        self.chunks: list[Chunk] = []

    def build(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        embeddings = self.model.encode(
            [c.texto for c in chunks], normalize_embeddings=True, show_progress_bar=False
        )
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(np.array(embeddings, dtype="float32"))

    def add(self, chunks: list[Chunk]) -> None:
        if self.index is None:
            self.build(chunks)
            return
        embeddings = self.model.encode(
            [c.texto for c in chunks], normalize_embeddings=True, show_progress_bar=False
        )
        self.index.add(np.array(embeddings, dtype="float32"))
        self.chunks.extend(chunks)

    def search(self, query: str, k: int = 5) -> list[tuple[Chunk, float]]:
        if self.index is None or not self.chunks:
            return []
        query_emb = self.model.encode([query], normalize_embeddings=True)
        scores, indices = self.index.search(np.array(query_emb, dtype="float32"), k)
        resultados = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            resultados.append((self.chunks[idx], float(score)))
        return resultados

    def save(self, dir_path: str) -> None:
        path = Path(dir_path)
        path.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(path / "index.faiss"))
        with open(path / "chunks.pkl", "wb") as f:
            pickle.dump(self.chunks, f)

    @classmethod
    def load(cls, dir_path: str, model_name: str = DEFAULT_MODEL) -> "VectorIndex":
        path = Path(dir_path)
        vi = cls(model_name=model_name)
        vi.index = faiss.read_index(str(path / "index.faiss"))
        with open(path / "chunks.pkl", "rb") as f:
            vi.chunks = pickle.load(f)
        return vi
