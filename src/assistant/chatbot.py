"""
chatbot.py
Sprint 4 - Entregável 4: Assistente Conversacional de Troubleshooting.
"""

import os
from dataclasses import dataclass, field

from src.assistant.context_builder import OperationalContext
from src.rag.retriever import Retriever

SYSTEM_PROMPT_TEMPLATE = """Você é um assistente técnico especialista em motores elétricos \
industriais, atuando como apoio a técnicos de manutenção em campo. Responda \
SEMPRE em português técnico claro.

Regras obrigatórias:
1. Baseie suas respostas EXCLUSIVAMENTE nos trechos de documentação fornecidos \
no contexto abaixo. Se a informação não estiver nos trechos, diga explicitamente \
que não encontrou a resposta na documentação disponível — nunca invente.
2. Ao final da resposta, cite a(s) fonte(s) usada(s) no formato [Fonte: doc_id, Seção: X].
3. Indique seu nível de confiança na resposta: Alta, Média ou Baixa.
4. Leve em conta o CONTEXTO OPERACIONAL ATUAL do ativo (alertas recentes, estado) \
ao formular a resposta — priorize causas compatíveis com o que já foi observado.

{contexto_operacional}
"""


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class TroubleshootingSession:
    """Memória de curto prazo da conversa (um objeto por sessão de troubleshooting)."""
    retriever: Retriever
    operational_context: OperationalContext
    api_key: str | None = None
    model: str = "openai/gpt-oss-120b"
    history: list[ChatMessage] = field(default_factory=list)
    max_history_turns: int = 6

    def __post_init__(self):
        self.api_key = self.api_key or os.environ.get("GROQ_API_KEY")

    def ask(self, pergunta: str, top_k_chunks: int = 4) -> str:
        contexto_docs = self.retriever.retrieve_as_context(
            pergunta, asset_tag=self.operational_context.asset_tag, top_k=top_k_chunks
        )
        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
            contexto_operacional=self.operational_context.to_prompt_block()
        )
        system_prompt += f"\n\nTRECHOS DA DOCUMENTAÇÃO TÉCNICA RECUPERADOS:\n{contexto_docs}"

        messages = [{"role": "system", "content": system_prompt}]
        for msg in self.history[-self.max_history_turns:]:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": pergunta})

        resposta = self._call_llm(messages)

        self.history.append(ChatMessage(role="user", content=pergunta))
        self.history.append(ChatMessage(role="assistant", content=resposta))
        return resposta

    def _call_llm(self, messages: list[dict]) -> str:
        from groq import Groq

        client = Groq(api_key=self.api_key)
        response = client.chat.completions.create(
            model=self.model, messages=messages, temperature=0.2
        )
        return response.choices[0].message.content

    def reset_history(self) -> None:
        self.history = []
