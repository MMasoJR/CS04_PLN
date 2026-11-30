"""
eval_retrieval.py
Sprint 4 - avalia a qualidade da recuperação: precisão e recall dos chunks
retornados vs. gabarito construído a partir dos documentos técnicos.
"""

from dataclasses import dataclass

from src.rag.retriever import Retriever


@dataclass
class RetrievalEvalResult:
    pergunta: str
    asset_tag: str | None
    precision_at_k: float
    recall_at_k: float
    chunk_ids_recuperados: list[str]
    secoes_recuperadas: list[str]


def evaluate_retriever(
    retriever: Retriever, gabarito: list[dict], top_k: int = 4
) -> dict:
    resultados = []
    for item in gabarito:
        recuperados = retriever.retrieve(
            item["pergunta"], asset_tag=item.get("asset_tag"), top_k=top_k
        )
        ids_recuperados = [r.chunk.id for r in recuperados]
        secoes_recuperadas = [r.chunk.secao for r in recuperados]

        if "chunk_ids_relevantes" in item and item["chunk_ids_relevantes"]:
            relevantes = set(item["chunk_ids_relevantes"])
            acertos = len(set(ids_recuperados) & relevantes)
            precision = acertos / len(ids_recuperados) if ids_recuperados else 0.0
            recall = acertos / len(relevantes) if relevantes else 0.0
        else:
            secao_esperada = item["secao_esperada"]
            asset_esperado = item.get("asset_tag")
            matches = [
                r for r in recuperados
                if secao_esperada in r.chunk.secao
                and (not asset_esperado or r.chunk.asset_tag == asset_esperado)
            ]
            precision = len(matches) / len(recuperados) if recuperados else 0.0
            recall = 1.0 if matches else 0.0

        resultados.append(
            RetrievalEvalResult(
                pergunta=item["pergunta"],
                asset_tag=item.get("asset_tag"),
                precision_at_k=round(precision, 3),
                recall_at_k=round(recall, 3),
                chunk_ids_recuperados=ids_recuperados,
                secoes_recuperadas=secoes_recuperadas,
            )
        )

    n = len(resultados) or 1
    return {
        "n_perguntas": len(resultados),
        "precision_media": round(sum(r.precision_at_k for r in resultados) / n, 3),
        "recall_media": round(sum(r.recall_at_k for r in resultados) / n, 3),
        "detalhes": resultados,
    }
