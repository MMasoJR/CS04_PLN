"""
report_generator.py
Sprint 3 - Entregável 2: montagem automatizada do Relatório Operacional.

Calcula automaticamente o período real a partir dos timestamps dos alertas
e garante rastreabilidade explícita dos sensores e ativos em todas as seções
(alertas emitidos, equipamentos em risco, tendências e recomendações).
"""

from collections import defaultdict

from src.nlp.alert_narrator import Alerta, AlertNarrator, Severidade
from src.nlp.event_classifier import EventClassifier, RelatorioOperacional

LIMITE_ALERTAS_CRITICOS_RISCO = 1


class ReportGenerator:
    def __init__(self, narrator: AlertNarrator | None = None, classifier: EventClassifier | None = None):
        self.narrator = narrator or AlertNarrator()
        self.classifier = classifier or EventClassifier()

    def build(self, alertas: list[Alerta], periodo: str | None = None) -> RelatorioOperacional:
        if not periodo and alertas:
            timestamps = [a.timestamp for a in alertas]
            inicio = min(timestamps).strftime("%Y-%m-%d %H:%M")
            fim = max(timestamps).strftime("%Y-%m-%d %H:%M")
            periodo = f"{inicio} a {fim}"
        elif not periodo:
            periodo = "Sem registros"

        relatorio = RelatorioOperacional(periodo=periodo)

        criticos_por_ativo: dict[str, list[Alerta]] = defaultdict(list)
        eventos_por_categoria: dict[str, list[Alerta]] = defaultdict(list)

        for alerta in alertas:
            texto = self.narrator.narrate(alerta)
            relatorio.alertas_emitidos.append({
                "texto": texto,
                "sensor_origem": alerta.sensor,
                "asset_tag": alerta.asset_tag,
                "timestamp": alerta.timestamp.isoformat(),
            })

            resultado = self.classifier.classify(texto)
            eventos_por_categoria[resultado.categoria].append(alerta)

            if alerta.severidade == Severidade.CRITICO:
                criticos_por_ativo[alerta.asset_tag].append(alerta)

        relatorio.equipamentos_em_risco = []
        for tag, lista_crit in criticos_por_ativo.items():
            if len(lista_crit) >= LIMITE_ALERTAS_CRITICOS_RISCO:
                fontes = ", ".join(
                    f"sensor `{a.sensor}` ({a.valor_atual}{a.unidade} vs baseline "
                    f"{a.baseline}{a.unidade}, {a.timestamp.strftime('%d/%m/%Y %H:%M')})"
                    for a in lista_crit
                )
                relatorio.equipamentos_em_risco.append(
                    f"**{tag}**: {len(lista_crit)} alerta(s) crítico(s) — origem: {fontes}"
                )

        total = len(alertas) or 1
        relatorio.tendencias = []
        for cat, lista_cat in sorted(eventos_por_categoria.items(), key=lambda x: len(x[1]), reverse=True):
            n = len(lista_cat)
            refs = ", ".join(f"{a.asset_tag}/{a.sensor}" for a in lista_cat)
            relatorio.tendencias.append(
                f"{cat.replace('_', ' ')}: {n} ocorrência(s) ({n / total:.0%} do total) — rastreabilidade: [{refs}]"
            )

        relatorio.recomendacoes = self._gerar_recomendacoes(relatorio, criticos_por_ativo)
        return relatorio

    def _gerar_recomendacoes(
        self, relatorio: RelatorioOperacional, criticos_por_ativo: dict[str, list[Alerta]]
    ) -> list[str]:
        recs = []
        if criticos_por_ativo:
            for tag, lista_crit in criticos_por_ativo.items():
                sensores = ", ".join(sorted({a.sensor for a in lista_crit}))
                recs.append(
                    f"Executar parada imediata e inspeção técnica no ativo `{tag}` "
                    f"(baseado em alerta crítico no(s) sensor(es): `{sensores}`)."
                )
        if not relatorio.alertas_emitidos:
            recs.append("Nenhum alerta no período; manter rotina normal de monitoramento.")
        else:
            ativos_monitorados = ", ".join(sorted({a["asset_tag"] for a in relatorio.alertas_emitidos}))
            recs.append(
                f"Revisar plano de manutenção preventiva dos ativos monitorados (`{ativos_monitorados}`) "
                "conforme intervalos de horas de operação dos manuais WEG W22."
            )
        return recs
