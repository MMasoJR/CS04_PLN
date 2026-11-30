"""
alert_narrator.py
Sprint 3 - Entregável 1: Sistema de Geração de Resumos Textuais de Alertas.

Converte parâmetros numéricos de alerta (ativo, sensor, valor, baseline, janela,
timestamp e severidade) em narrativas técnicas acessíveis em português,
contemplando desvios positivos e negativos, timestamp formatado e recomendações
específicas alinhadas aos manuais de cada ativo.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Severidade(str, Enum):
    LEVE = "leve"
    MODERADO = "moderado"
    CRITICO = "critico"


@dataclass
class Alerta:
    asset_tag: str
    sensor: str
    valor_atual: float
    baseline: float
    unidade: str
    janela_horas: float
    timestamp: datetime
    severidade: Severidade

    @property
    def desvio(self) -> float:
        return round(self.valor_atual - self.baseline, 2)

    @property
    def desvio_percentual(self) -> float:
        if self.baseline == 0:
            return 0.0
        return round((self.desvio / self.baseline) * 100, 1)


# Recomendações alinhadas aos manuais técnicos por (asset_tag, sensor)
RECOMENDACOES_POR_ATIVO = {
    ("MTR-042", "temperatura_enrolamento"): (
        "verificação imediata de obstrução no duto de ar ou nas aletas de refrigeração "
        "(manter raio mínimo livre de 20 cm), funcionamento do ventilador acoplado ao eixo, "
        "sobrecarga mecânica na carga acoplada e temperatura ambiente"
    ),
    ("MTR-042", "vibracao"): (
        "verificação do alinhamento com o equipamento acoplado e do estado dos rolamentos "
        "antes de religar o motor"
    ),
    ("MTR-042", "corrente"): (
        "verificação do torque de aperto dos terminais e da qualidade da rede de alimentação"
    ),
    ("MTR-017", "vibracao"): (
        "inspeção física imediata de rolamentos, alinhamento do eixo com a bomba centrífuga "
        "acoplada (relógio comparador ou laser) e torque de fixação da base do motor"
    ),
    ("MTR-017", "temperatura_rolamento"): (
        "substituição imediata do rolamento antes de retornar o motor à operação normal"
    ),
    ("MTR-005", "corrente"): (
        "verificação da carga acoplada, qualidade da rede de alimentação e torque de aperto "
        "dos terminais de conexão"
    ),
}

RECOMENDACOES_FALLBACK = {
    "temperatura_enrolamento": "verificação do sistema de refrigeração e ventilação forçada",
    "vibracao": "inspeção de rolamentos, alinhamento do eixo e fixação da base",
    "corrente": "verificação de carga acoplada, terminais e rede de alimentação",
    "temperatura_rolamento": "verificação de lubrificação e desgaste do rolamento",
}

DEFAULT_RECOMENDACAO = "inspeção técnica do equipamento pela equipe de manutenção"

TEMPLATES = {
    Severidade.LEVE: (
        "[{timestamp_fmt}] Alerta leve detectado no Motor {asset_tag}. "
        "O sensor de {sensor_label} apresentou desvio de {sinal}{desvio}{unidade} "
        "{direcao} baseline nas últimas {janela_horas:.0f} horas ({desvio_pct}%). "
        "Trata-se de uma variação dentro de margem de atenção; recomenda-se "
        "monitoramento contínuo, sem necessidade de intervenção imediata."
    ),
    Severidade.MODERADO: (
        "[{timestamp_fmt}] Alerta moderado detectado no Motor {asset_tag}. "
        "A {sensor_label} apresentou desvio de {sinal}{desvio}{unidade} {direcao} "
        "baseline nas últimas {janela_horas:.0f} horas ({desvio_pct}%). "
        "Recomenda-se {recomendacao} nas próximas horas para evitar agravamento."
    ),
    Severidade.CRITICO: (
        "[{timestamp_fmt}] Alerta CRÍTICO detectado no Motor {asset_tag}. "
        "A {sensor_label} apresentou desvio severo de {sinal}{desvio}{unidade} "
        "{direcao} baseline nas últimas {janela_horas:.0f} horas ({desvio_pct}%). "
        "Este comportamento indica risco iminente de falha. Recomenda-se "
        "{recomendacao} e PARADA IMEDIATA do equipamento."
    ),
}

SENSOR_LABELS = {
    "temperatura_enrolamento": "temperatura do enrolamento",
    "vibracao": "vibração",
    "corrente": "corrente elétrica",
    "temperatura_rolamento": "temperatura do rolamento",
}


class AlertNarrator:
    def __init__(self, templates: dict | None = None):
        self.templates = templates or TEMPLATES

    def narrate(self, alerta: Alerta) -> str:
        template = self.templates[alerta.severidade]
        sensor_label = SENSOR_LABELS.get(alerta.sensor, alerta.sensor.replace("_", " "))
        recomendacao = RECOMENDACOES_POR_ATIVO.get(
            (alerta.asset_tag, alerta.sensor),
            RECOMENDACOES_FALLBACK.get(alerta.sensor, DEFAULT_RECOMENDACAO),
        )
        desvio = alerta.desvio
        sinal = "+" if desvio >= 0 else ""
        direcao = "acima do" if desvio >= 0 else "abaixo do"
        timestamp_fmt = alerta.timestamp.strftime("%d/%m/%Y %H:%M")

        return template.format(
            timestamp_fmt=timestamp_fmt,
            asset_tag=alerta.asset_tag,
            sensor_label=sensor_label,
            sinal=sinal,
            desvio=desvio,
            direcao=direcao,
            desvio_pct=alerta.desvio_percentual,
            unidade=alerta.unidade,
            janela_horas=alerta.janela_horas,
            recomendacao=recomendacao,
        )

    def narrate_batch(self, alertas: list[Alerta]) -> list[dict]:
        return [{"alerta": a, "texto": self.narrate(a)} for a in alertas]
