# Relatório Operacional — 2026-08-31 19:30 a 2026-08-31 22:40

## Alertas emitidos
- [31/08/2026 19:30] Alerta moderado detectado no Motor MTR-042. A temperatura do enrolamento apresentou desvio de +18.0°C acima do baseline nas últimas 3 horas (30.0%). Recomenda-se verificação imediata de obstrução no duto de ar ou nas aletas de refrigeração (manter raio mínimo livre de 20 cm), funcionamento do ventilador acoplado ao eixo, sobrecarga mecânica na carga acoplada e temperatura ambiente nas próximas horas para evitar agravamento. _(fonte: sensor `temperatura_enrolamento`, ativo `MTR-042`, 2026-08-31T19:30:00)_
- [31/08/2026 20:15] Alerta CRÍTICO detectado no Motor MTR-042. A temperatura do enrolamento apresentou desvio severo de +32.0°C acima do baseline nas últimas 2 horas (53.3%). Este comportamento indica risco iminente de falha. Recomenda-se verificação imediata de obstrução no duto de ar ou nas aletas de refrigeração (manter raio mínimo livre de 20 cm), funcionamento do ventilador acoplado ao eixo, sobrecarga mecânica na carga acoplada e temperatura ambiente e PARADA IMEDIATA do equipamento. _(fonte: sensor `temperatura_enrolamento`, ativo `MTR-042`, 2026-08-31T20:15:00)_
- [31/08/2026 20:45] Alerta moderado detectado no Motor MTR-017. A vibração apresentou desvio de +2.2mm/s acima do baseline nas últimas 6 horas (73.3%). Recomenda-se inspeção física imediata de rolamentos, alinhamento do eixo com a bomba centrífuga acoplada (relógio comparador ou laser) e torque de fixação da base do motor nas próximas horas para evitar agravamento. _(fonte: sensor `vibracao`, ativo `MTR-017`, 2026-08-31T20:45:00)_
- [31/08/2026 21:15] Alerta CRÍTICO detectado no Motor MTR-017. A vibração apresentou desvio severo de +5.1mm/s acima do baseline nas últimas 1 horas (170.0%). Este comportamento indica risco iminente de falha. Recomenda-se inspeção física imediata de rolamentos, alinhamento do eixo com a bomba centrífuga acoplada (relógio comparador ou laser) e torque de fixação da base do motor e PARADA IMEDIATA do equipamento. _(fonte: sensor `vibracao`, ativo `MTR-017`, 2026-08-31T21:15:00)_
- [31/08/2026 22:00] Alerta leve detectado no Motor MTR-005. O sensor de corrente elétrica apresentou desvio de +1.5A acima do baseline nas últimas 12 horas (5.2%). Trata-se de uma variação dentro de margem de atenção; recomenda-se monitoramento contínuo, sem necessidade de intervenção imediata. _(fonte: sensor `corrente`, ativo `MTR-005`, 2026-08-31T22:00:00)_
- [31/08/2026 22:40] Alerta moderado detectado no Motor MTR-005. A corrente elétrica apresentou desvio de +6.0A acima do baseline nas últimas 1 horas (20.7%). Recomenda-se verificação da carga acoplada, qualidade da rede de alimentação e torque de aperto dos terminais de conexão nas próximas horas para evitar agravamento. _(fonte: sensor `corrente`, ativo `MTR-005`, 2026-08-31T22:40:00)_

## Equipamentos em risco
- **MTR-042**: 1 alerta(s) crítico(s) — origem: sensor `temperatura_enrolamento` (92.0°C vs baseline 60.0°C, 31/08/2026 20:15)
- **MTR-017**: 1 alerta(s) crítico(s) — origem: sensor `vibracao` (8.1mm/s vs baseline 3.0mm/s, 31/08/2026 21:15)

## Tendências observadas
- anomalia eletrica: 4 ocorrência(s) (67% do total) — rastreabilidade: [MTR-042/temperatura_enrolamento, MTR-042/temperatura_enrolamento, MTR-005/corrente, MTR-005/corrente]
- anomalia mecanica: 2 ocorrência(s) (33% do total) — rastreabilidade: [MTR-017/vibracao, MTR-017/vibracao]

## Recomendações preliminares
- Executar parada imediata e inspeção técnica no ativo `MTR-042` (baseado em alerta crítico no(s) sensor(es): `temperatura_enrolamento`).
- Executar parada imediata e inspeção técnica no ativo `MTR-017` (baseado em alerta crítico no(s) sensor(es): `vibracao`).
- Revisar plano de manutenção preventiva dos ativos monitorados (`MTR-005, MTR-017, MTR-042`) conforme intervalos de horas de operação dos manuais WEG W22.