"""
context_builder.py
Sprint 4 - Entregável 4: injeta os resumos de alerta e o estado operacional
atual (produzidos na Sprint 3) como contexto adicional no prompt do
assistente, permitindo respostas sensíveis à situação real do ativo.
"""

from dataclasses import dataclass

from src.nlp.event_classifier import RelatorioOperacional


@dataclass
class OperationalContext:
    asset_tag: str
    alertas_recentes: list[str]
    estado_atual: str

    def to_prompt_block(self) -> str:
        alertas_fmt = "\n".join(f"- {a}" for a in self.alertas_recentes) or "- Nenhum alerta recente."
        return (
            f"CONTEXTO OPERACIONAL ATUAL (ativo {self.asset_tag}):\n"
            f"Estado classificado: {self.estado_atual}\n"
            f"Alertas recentes:\n{alertas_fmt}"
        )


def build_context_from_report(relatorio: RelatorioOperacional, asset_tag: str) -> OperationalContext:
    """Extrai o contexto de um único ativo a partir do objeto RelatorioOperacional."""
    alertas_do_ativo = [
        a["texto"] for a in relatorio.alertas_emitidos if a["asset_tag"] == asset_tag
    ]
    em_risco = any(asset_tag in item for item in relatorio.equipamentos_em_risco)
    estado = "anomalia_critica" if em_risco else ("alerta_ativo" if alertas_do_ativo else "operacao_normal")
    return OperationalContext(asset_tag=asset_tag, alertas_recentes=alertas_do_ativo, estado_atual=estado)


def build_context_from_markdown(relatorio_md: str, asset_tag: str) -> OperationalContext:
    """Carrega o contexto operacional diretamente do arquivo Markdown salvo pela Sprint 3."""
    alertas_do_ativo = [
        linha.strip().lstrip("- ")
        for linha in relatorio_md.splitlines()
        if linha.strip().startswith("- ") and asset_tag in linha and "fonte:" in linha
    ]
    em_risco = any(
        linha.strip().startswith("- ") and f"**{asset_tag}**" in linha
        for linha in relatorio_md.splitlines()
    )
    estado = "anomalia_critica" if em_risco else ("alerta_ativo" if alertas_do_ativo else "operacao_normal")
    return OperationalContext(asset_tag=asset_tag, alertas_recentes=alertas_do_ativo, estado_atual=estado)
