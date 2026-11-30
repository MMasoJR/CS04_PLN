# Relatório Final — Sprints 3 e 4 (PLN)

**Projeto:** Digital Twin para Monitoramento e Manutenção Preditiva de Motores Elétricos Industriais (Challenge FIAP · Forzy)



---



## 1. Visão Geral da Arquitetura



A solução integra duas frentes de Processamento de Linguagem Natural sobre a plataforma de monitoramento preditivo dos motores elétricos industriais (`MTR-042`, `MTR-017` e `MTR-005`, família WEG W22 IE3 Premium):



1. **Módulo de Inteligência Operacional (Sprint 3 — `src/nlp/`):** Converte alertas numéricos em narrativas técnicas com timestamp e direção de desvio (`alert_narrator.py`), classifica eventos operacionais e ordens de manutenção nas 5 categorias exigidas (`event_classifier.py`), consolida relatórios operacionais com rastreabilidade integral por sensor/ativo (`report_generator.py`) e avalia a qualidade textual via ROUGE e checklist humano (`metrics.py`).

2. **Assistente Conversacional de Troubleshooting com RAG (Sprint 4 — `src/rag/` e `src/assistant/`):** Indexa os 3 manuais técnicos em base vetorial FAISS com chunking estrutural (`chunking.py`, `indexer.py`), aplica re-ranking contextual por `asset_tag` (`retriever.py`), injeta o relatório operacional da Sprint 3 como contexto em tempo real (`context_builder.py`, `chatbot.py`) e avalia a qualidade de recuperação e resposta sobre o gabarito de 20 perguntas (`eval_retrieval.py`, `eval_assistant.py`).



---



## 2. Sprint 3 — Geração de Narrativas, Classificação e Relatório Operacional



### 2.1 Templates de Narrativa (`alert_narrator.py`)

Cada alerta recebe `asset_tag`, `sensor`, `valor_atual`, `baseline`, `unidade`, `janela_horas`, `timestamp` (`DD/MM/AAAA HH:MM`) e `severidade`:

- **Alerta Leve:** Informa desvio absoluto e percentual (`acima do` ou `abaixo do` baseline), contextualiza como variação dentro da margem de atenção e recomenda apenas monitoramento contínuo.

- **Alerta Moderado:** Destaca o desvio e aciona recomendações específicas mapeadas por `(asset_tag, sensor)` conforme os manuais técnicos (ex.: limpeza de aletas com raio livre de 20 cm no `MTR-042`; alinhamento eixo-bomba no `MTR-017`; torque de terminais e rede no `MTR-005`).

- **Alerta Crítico:** Sinaliza risco iminente de falha, lista os passos imediatos do manual do ativo afetado e determina **PARADA IMEDIATA** do equipamento.



*Tratamento de desvios negativos:* O módulo calcula `sinal = "+" if desvio >= 0 else ""` e `direcao = "acima do" if desvio >= 0 else "abaixo do"`, evitando contradições semânticas quando a leitura cai abaixo do baseline.



### 2.2 Classificação Textual (`event_classifier.py`)

Classificação zero-shot via LLM (`openai/gpt-oss-120b` via Groq API, `temperature=0`, saída JSON) nas 5 categorias exigidas:

- `manutencao_corretiva`

- `manutencao_preventiva`

- `anomalia_eletrica`

- `anomalia_mecanica`

- `operacao_normal`



O dataset `data/eventos_classificacao.csv` reúne 12 eventos balanceados cobrindo todas as 5 classes (incluindo ordens de manutenção preventiva e corretiva extraídas dos procedimentos dos manuais WEG W22), permitindo o cálculo completo de *Precision*, *Recall* e *F1-score* por categoria via `evaluate_f1()`.



### 2.3 Relatório Operacional e Rastreabilidade (`report_generator.py`)

O período do relatório é derivado automaticamente do intervalo `[min(timestamp), max(timestamp)]` dos alertas processados. Cada afirmação nas seções *Alertas emitidos*, *Equipamentos em risco*, *Tendências observadas* e *Recomendações preliminares* referencia explicitamente o ativo e o sensor de origem (`asset_tag` e `sensor`). O relatório consolidado é persistido em `docs/relatorio_operacional_sprint3.md` para consumo direto pelo assistente da Sprint 4.



### 2.4 Avaliação Textual (ROUGE + Checklist Manual)

- **ROUGE (6 alertas de teste vs. referências em `data/alerts_test.csv`):**

  - **ROUGE-1 médio:** `0.4526`

  - **ROUGE-2 médio:** `0.2656`

  - **ROUGE-L médio:** `0.4136`

- **Checklist Manual de Clareza, Precisão e Utilidade (escala 0–2 por critério, aplicado aos 6 resumos gerados):**



| ID do Alerta | Clareza (0–2) | Precisão (0–2) | Utilidade (0–2) | Total (0–6) | Observação |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `MTR-042_temp_mod` | 2 | 2 | 2 | 6 | Timestamp, desvio +18.0°C e passos do manual (aletas 20 cm, ventilador). |
| `MTR-042_temp_crit` | 2 | 2 | 2 | 6 | Indica risco iminente e parada imediata alinhada ao manual do MTR-042. |
| `MTR-017_vib_mod` | 2 | 2 | 2 | 6 | Aponta desalinhamento eixo-bomba e inspeção de rolamentos/base. |
| `MTR-017_vib_crit` | 2 | 2 | 2 | 6 | Determina parada imediata para vibração acima de 7.0 mm/s RMS. |
| `MTR-005_corr_leve` | 2 | 2 | 1 | 5 | Preciso ao indicar monitoramento contínuo sem intervenção imediata. |
| `MTR-005_corr_mod` | 2 | 2 | 2 | 6 | Orienta verificação de carga acoplada, rede e torque dos terminais. |
| **Média Geral** | **2.00** | **2.00** | **1.83** | **5.83** | **97.2% da pontuação máxima** |



---



## 3. Sprint 4 — Pipeline RAG e Assistente Conversacional



### 3.1 Indexação dos 3 Manuais e Re-ranking (`src/rag/`)

- **Corpus completo:** Os três manuais técnicos (`manual_mtr042.txt`, `manual_mtr017.txt`, `manual_mtr005.txt`) são segmentados por cabeçalhos técnicos (`1. Especificações Gerais`, `2. Procedimento de Manutenção Preventiva`, etc.) com janela deslizante de 1.500 caracteres e overlap de 200 caracteres.

- **Base Vetorial:** Embeddings multilíngues (`paraphrase-multilingual-MiniLM-L12-v2`) normalizados e indexados em `faiss.IndexFlatIP` (similaridade de cosseno).

- **Retriever Contextual:** Recupera `top_k_inicial=12` candidatos e aplica bônus de re-ranking (`+0.15`) quando `chunk.asset_tag` coincide com o motor em diagnóstico.



### 3.2 Assistente Conversacional (`src/assistant/`)

- **Prompt de Sistema:** Persona de engenheiro especialista em motores elétricos industriais com restrição estrita aos trechos recuperados, citação obrigatória `[Fonte: doc_id, Seção: X]` e declaração de nível de confiança (`Alta`, `Média` ou `Baixa`).

- **Memória e Contexto Operacional:** Mantém histórico de até 6 turnos (`TroubleshootingSession`) e injeta o contexto operacional real extraído de `docs/relatorio_operacional_sprint3.md` via `build_context_from_markdown()`.



### 3.3 Avaliação sobre as 20 Perguntas (`data/qa_troubleshooting.csv`)

O notebook `notebooks/sprint4_pln_rag.ipynb` executa a avaliação integral sobre as 20 perguntas do gabarito (`qa_troubleshooting.csv`), medindo tanto a recuperação (`evaluate_retriever`) quanto a qualidade das respostas (`AssistantEvaluator` — *Faithfulness*, *Answer Relevancy* e *Context Precision*), e exporta todos os insumos individuais (pergunta, chunks recuperados, resposta gerada, resposta de referência e notas/justificativa do juiz) em `docs/avaliacao_rag_detalhada.json` e `docs/avaliacao_rag_detalhada.csv`.



### 3.4 Demonstração em 3 Cenários de Falha

1. **Cenário 1 — Anomalia Elétrica (`MTR-042`):** Superaquecimento do enrolamento (92°C) com contexto operacional crítico ativo; o assistente prioriza verificação de obstrução de aletas (20 cm), ventilador acoplado e carga.

2. **Cenário 2 — Anomalia Mecânica (`MTR-017`):** Vibração severa (8.1 mm/s RMS) combinada com temperatura de rolamento acima de 70°C; o assistente confirma falha de rolamento e recomenda parada imediata e substituição.

3. **Cenário 3 — Manutenção Preventiva (`MTR-005`):** Consulta aos intervalos preventivos (500h lubrificação, 2000h troca de óleo, medição semestral de isolamento e limpeza anual de aletas/terminais).



- **Vídeo de Demonstração (YouTube — Não Listado):** https://youtu.be/n-zvxKPUFXo



---



## 4. Limitações Identificadas e Estratégias de Mitigação



| Limitação Identificada | Impacto Observado | Estratégia de Mitigação Adotada |
| :--- | :--- | :--- |
| Perguntas fora do escopo dos manuais (ex.: preços de peças ou motores não cadastrados) | Risco de o LLM completar com conhecimento paramétrico genérico. | Regra explícita no `SYSTEM_PROMPT_TEMPLATE` instruindo recusa fundamentada quando a informação não consta nos chunks recuperados, acompanhada de confiança `Baixa`. |
| Sobreposição terminológica entre manuais WEG W22 | Seções semelhantes (ex.: *Especificações Gerais* e *Manutenção Preventiva*) aparecem nos 3 manuais. | Metadado `asset_tag` por chunk combinado com re-ranking contextual (`BONUS_ASSET_MATCH = +0.15`) no `Retriever`. |
| Sensibilidade de classificação entre alerta leve e anomalia elétrica | Variações pequenas de corrente (+4.5%) podem ser confundidas com falha elétrica sem contexto do fator de serviço. | Inclusão de exemplos rotulados das 5 classes no conjunto de validação e injeção dos limiares nominais do manual no contexto operacional. |
| Limites de taxa (TPM/RPM) na API gratuita do Groq | Execução em lote das 20 perguntas de avaliação pode atingir limite de requisições por minuto. | Pausa controlada (`sleep_sec=2.0`) entre chamadas em `evaluate_batch` e salvamento incremental em `docs/avaliacao_rag_detalhada.json`. |