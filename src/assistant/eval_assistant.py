"""
eval_assistant.py
Sprint 4 - Entregável 5: avaliação da solução conversacional com salvamento
individual de respostas, contextos recuperados e julgamentos (LLM-as-judge).
"""

import json
import os
import time
from dataclasses import asdict, dataclass

JUDGE_SYSTEM_PROMPT = """Você é um avaliador rigoroso de sistemas de Question \
Answering técnico. Dado: (1) a pergunta, (2) os trechos de contexto recuperados, \
(3) a resposta gerada pelo assistente, e (4) a resposta de referência (ground truth), \
avalie três métricas, cada uma de 0.0 a 1.0:

- faithfulness: a resposta gerada está sustentada pelos trechos de contexto \
(sem inventar informação que não está lá)?
- answer_relevancy: a resposta gerada realmente responde à pergunta feita?
- context_precision: os trechos de contexto recuperados são relevantes para \
responder a essa pergunta específica?

Responda APENAS com JSON: {"faithfulness": <float>, "answer_relevancy": <float>, \
"context_precision": <float>, "justificativa": "<1-2 frases>"}"""


@dataclass
class EvalCase:
    pergunta: str
    contexto_recuperado: str
    resposta_gerada: str
    resposta_referencia: str
    asset_tag: str = ""


@dataclass
class EvalScore:
    pergunta: str
    asset_tag: str
    contexto_recuperado: str
    resposta_gerada: str
    resposta_referencia: str
    faithfulness: float
    answer_relevancy: float
    context_precision: float
    justificativa: str


class AssistantEvaluator:
    def __init__(self, api_key: str | None = None, model: str = "openai/gpt-oss-120b"):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        self.model = model

    def _judge(self, caso: EvalCase) -> EvalScore:
        from groq import Groq

        client = Groq(api_key=self.api_key)
        user_content = (
            f"PERGUNTA: {caso.pergunta}\n\n"
            f"CONTEXTO RECUPERADO:\n{caso.contexto_recuperado}\n\n"
            f"RESPOSTA GERADA:\n{caso.resposta_gerada}\n\n"
            f"RESPOSTA DE REFERÊNCIA:\n{caso.resposta_referencia}"
        )
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )
        data = json.loads(response.choices[0].message.content)
        return EvalScore(
            pergunta=caso.pergunta,
            asset_tag=caso.asset_tag,
            contexto_recuperado=caso.contexto_recuperado,
            resposta_gerada=caso.resposta_gerada,
            resposta_referencia=caso.resposta_referencia,
            faithfulness=float(data.get("faithfulness", 0.0)),
            answer_relevancy=float(data.get("answer_relevancy", 0.0)),
            context_precision=float(data.get("context_precision", 0.0)),
            justificativa=data.get("justificativa", ""),
        )

    def evaluate_batch(self, casos: list[EvalCase], sleep_sec: float = 2.0) -> dict:
        scores: list[EvalScore] = []
        for c in casos:
            scores.append(self._judge(c))
            if sleep_sec > 0:
                time.sleep(sleep_sec)
        n = len(scores) or 1
        return {
            "faithfulness_media": round(sum(s.faithfulness for s in scores) / n, 3),
            "answer_relevancy_media": round(sum(s.answer_relevancy for s in scores) / n, 3),
            "context_precision_media": round(sum(s.context_precision for s in scores) / n, 3),
            "n_casos": n,
            "detalhes": [asdict(s) for s in scores],
        }
