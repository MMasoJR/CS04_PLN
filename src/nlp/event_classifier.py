"""
event_classifier.py
Sprint 3 - Entregável 2: Classificação Textual e Relatório de Estado Operacional
"""

import json
import os
from dataclasses import dataclass, field

CATEGORIAS = [
    "manutencao_corretiva",
    "manutencao_preventiva",
    "anomalia_eletrica",
    "anomalia_mecanica",
    "operacao_normal",
]

SYSTEM_PROMPT = f"""Você é um classificador especialista em eventos de manutenção \
industrial de motores elétricos. Dado o texto de um evento (alerta, log ou \
registro de manutenção), classifique-o em EXATAMENTE uma das categorias abaixo:

{chr(10).join(f"- {c}" for c in CATEGORIAS)}

Responda APENAS com um JSON no formato:
{{"categoria": "<uma_das_categorias_acima>", "confianca": <float 0-1>}}
Sem texto adicional, sem markdown."""


@dataclass
class ClassificationResult:
    texto: str
    categoria: str
    confianca: float


class EventClassifier:
    def __init__(self, api_key: str | None = None, model: str = "openai/gpt-oss-120b"):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        self.model = model

    def _call_llm(self, texto: str) -> dict:
        from groq import Groq

        client = Groq(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": texto},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)

    def classify(self, texto: str) -> ClassificationResult:
        raw = self._call_llm(texto)
        categoria = raw.get("categoria", "operacao_normal")
        if categoria not in CATEGORIAS:
            categoria = "operacao_normal"
        return ClassificationResult(
            texto=texto,
            categoria=categoria,
            confianca=float(raw.get("confianca", 0.0)),
        )

    def classify_batch(self, textos: list[str]) -> list[ClassificationResult]:
        return [self.classify(t) for t in textos]


def evaluate_f1(predicoes: list[ClassificationResult], gabarito: list[str]) -> dict:
    from sklearn.metrics import classification_report

    y_pred = [p.categoria for p in predicoes]
    y_true = gabarito
    return classification_report(
        y_true, y_pred, labels=CATEGORIAS, output_dict=True, zero_division=0
    )


@dataclass
class RelatorioOperacional:
    periodo: str
    alertas_emitidos: list[dict] = field(default_factory=list)
    equipamentos_em_risco: list[str] = field(default_factory=list)
    tendencias: list[str] = field(default_factory=list)
    recomendacoes: list[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        linhas = [f"# Relatório Operacional — {self.periodo}\n"]
        linhas.append("## Alertas emitidos")
        for a in self.alertas_emitidos:
            linhas.append(
                f"- {a['texto']} _(fonte: sensor `{a['sensor_origem']}`, "
                f"ativo `{a['asset_tag']}`, {a['timestamp']})_"
            )
        linhas.append("\n## Equipamentos em risco")
        linhas.extend(f"- {e}" for e in self.equipamentos_em_risco)
        linhas.append("\n## Tendências observadas")
        linhas.extend(f"- {t}" for t in self.tendencias)
        linhas.append("\n## Recomendações preliminares")
        linhas.extend(f"- {r}" for r in self.recomendacoes)
        return "\n".join(linhas)
