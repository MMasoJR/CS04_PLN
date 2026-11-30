"""
retriever.py
Sprint 4 - Pipeline RAG: retriever com re-ranking por relevância contextual,
usando o estado atual do equipamento (asset_tag) como filtro de busca.
"""

from dataclasses import dataclass

from src.rag.chunking import Chunk
from src.rag.indexer import VectorIndex

BONUS_ASSET_MATCH = 0.15


@dataclass
class RetrievedChunk:
    chunk: Chunk
    score_base: float
    score_final: float


class Retriever:
    def __init__(self, index: VectorIndex):
        self.index = index

    def retrieve(
        self,
        query: str,
        asset_tag: str | None = None,
        top_k: int = 4,
        top_k_inicial: int = 12,
    ) -> list[RetrievedChunk]:
        candidatos = self.index.search(query, k=top_k_inicial)

        rerankeados = []
        for chunk, score in candidatos:
            score_final = score
            if asset_tag and chunk.asset_tag == asset_tag:
                score_final += BONUS_ASSET_MATCH
            rerankeados.append(RetrievedChunk(chunk=chunk, score_base=score, score_final=score_final))

        rerankeados.sort(key=lambda r: r.score_final, reverse=True)
        return rerankeados[:top_k]

    def retrieve_as_context(self, query: str, asset_tag: str | None = None, top_k: int = 4) -> str:
        resultados = self.retrieve(query, asset_tag=asset_tag, top_k=top_k)
        blocos = []
        for r in resultados:
            blocos.append(
                f"[Fonte: {r.chunk.doc_id} | Seção: {r.chunk.secao} | "
                f"Relevância: {r.score_final:.2f}]\n{r.chunk.texto}"
            )
        return "\n\n---\n\n".join(blocos)
