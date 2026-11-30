"""
metrics.py
Sprint 3 - avaliação dos textos gerados (resumos de alerta e relatório) via ROUGE,
mais checklist manual de clareza/precisão/utilidade.
"""

from dataclasses import dataclass

from rouge_score import rouge_scorer


@dataclass
class RougeResult:
    rouge1: float
    rouge2: float
    rougeL: float


def compute_rouge(gerado: str, referencia: str) -> RougeResult:
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
    scores = scorer.score(referencia, gerado)
    return RougeResult(
        rouge1=round(scores["rouge1"].fmeasure, 4),
        rouge2=round(scores["rouge2"].fmeasure, 4),
        rougeL=round(scores["rougeL"].fmeasure, 4),
    )


def compute_rouge_batch(gerados: list[str], referencias: list[str]) -> dict:
    assert len(gerados) == len(referencias), "listas devem ter o mesmo tamanho"
    resultados = [compute_rouge(g, r) for g, r in zip(gerados, referencias)]
    n = len(resultados)
    return {
        "rouge1_medio": round(sum(r.rouge1 for r in resultados) / n, 4),
        "rouge2_medio": round(sum(r.rouge2 for r in resultados) / n, 4),
        "rougeL_medio": round(sum(r.rougeL for r in resultados) / n, 4),
        "n_amostras": n,
    }


CHECKLIST_CRITERIOS = ["clareza", "precisao", "utilidade"]


@dataclass
class ChecklistItem:
    texto_id: str
    clareza: int
    precisao: int
    utilidade: int

    @property
    def total(self) -> int:
        return self.clareza + self.precisao + self.utilidade


def resumo_checklist(items: list[ChecklistItem]) -> dict:
    n = len(items)
    if n == 0:
        return {c: 0.0 for c in CHECKLIST_CRITERIOS}
    return {
        "clareza_media": round(sum(i.clareza for i in items) / n, 2),
        "precisao_media": round(sum(i.precisao for i in items) / n, 2),
        "utilidade_media": round(sum(i.utilidade for i in items) / n, 2),
        "n_avaliado": n,
    }
