# CS04_PLN — Sprints 3 e 4: Inteligência Operacional e Integração da Solução
**Challenge FIAP · Forzy | Processamento de Linguagem Natural**

## Estrutura do Projeto

```text
CS04_PLN/
├── README.md
├── requirements.txt
├── .gitignore
├── notebooks/
│   ├── sprint3_pln_alertas.ipynb            # Geração de narrativas, classificação 5 classes, relatório e ROUGE/checklist
│   └── sprint4_pln_rag_2.ipynb              # RAG com 3 manuais, assistente com contexto operacional e avaliação 20 Q&A
├── src/
│   ├── nlp/
│   │   ├── alert_narrator.py                # Templates (leve, moderado, crítico), timestamp, desvios +/- e recomendações por ativo
│   │   ├── event_classifier.py              # Classificação zero-shot (5 categorias) e cálculo de F1-score
│   │   ├── report_generator.py              # Relatório operacional com período dinâmico e rastreabilidade por sensor/ativo
│   │   └── metrics.py                       # Avaliação ROUGE-1/2/L e checklist manual (clareza, precisão, utilidade)
│   ├── rag/
│   │   ├── chunking.py                      # Chunking por cabeçalhos técnicos com overlap e tag de ativo (16 chunks)
│   │   ├── indexer.py                       # Embeddings multilíngues + índice FAISS
│   │   ├── retriever.py                     # Retriever com re-ranking por asset_tag
│   │   └── eval_retrieval.py                # Avaliação de Precision@k e Recall@k sobre o gabarito
│   └── assistant/
│       ├── context_builder.py               # Carrega contexto operacional da Sprint 3 (objeto ou Markdown)
│       ├── chatbot.py                       # Assistente conversacional com memória de curto prazo e citação de fontes
│       └── eval_assistant.py                # Avaliação LLM-as-judge (faithfulness, relevancy, precision) com logs individuais
├── data/
│   ├── docs/
│   │   ├── manual_mtr042.txt                # Manual técnico WEG W22 75 kW (MTR-042)
│   │   ├── manual_mtr017.txt                # Manual técnico WEG W22 30 kW (MTR-017)
│   │   └── manual_mtr005.txt                # Manual técnico WEG W22 15 kW (MTR-005)
│   ├── alerts_test.csv                      # 6 alertas com timestamp e referências para ROUGE
│   ├── eventos_classificacao.csv            # 12 eventos cobrindo todas as 5 classes (inclui corretiva e preventiva)
│   └── qa_troubleshooting.csv               # 20 perguntas de troubleshooting com ground truth e seção esperada
└── docs/
    ├── relatorio_operacional_sprint3.md     # Relatório gerado na Sprint 3 e consumido pelo assistente na Sprint 4
    ├── avaliacao_rag_detalhada.json         # Métricas consolidadas e julgamentos individuais nas 20 perguntas (JSON)
    ├── avaliacao_rag_detalhada.csv          # Julgamentos individuais nas 20 perguntas (CSV)
    └── relatorio_final_pln.md               # Documento final unificado da entrega
```

## Resultados Consolidados (Sprint 4 — 20 Perguntas)

1. **Retriever (`top_k = 4`, 16 chunks indexados):**
   - `Recall@4`: **1.0000** (100% das seções-alvo recuperadas no top-4)
   - `Precision@4`: **0.2500** (teto máximo para 1 seção-alvo por pergunta em k = 4)
2. **Assistente RAG (`openai/gpt-oss-120b` via Groq, `temperature = 0.2`, LLM-as-Judge):**
   - `Faithfulness`: **0.8850**
   - `Answer Relevancy`: **0.9500**
   - `Context Precision`: **0.5300**
3. **Validação Qualitativa:** 3 cenários de troubleshooting (`MTR-042` superaquecimento 92°C com memória multi-turno, `MTR-017` vibração 8.1 mm/s + rolamento 75°C e `MTR-005` preventiva) + recusa fundamentada para pergunta fora de escopo (preço/prazo do rolamento SKF 6309, confiança Baixa).

## Vídeo de Demonstração (YouTube — Não Listado)

- Link: https://youtu.be/n-zvxKPUFXo

## Como Executar no Google Colab

1. Monte o Google Drive no Colab e aponte a raiz para a pasta `CS04_PLN`:

```python
from google.colab import drive
drive.mount('/content/drive')
%cd /content/drive/MyDrive/CS04_PLN
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Configure a variável `GROQ_API_KEY` nos *Secrets* do Colab (ou via `os.environ["GROQ_API_KEY"]`).
4. Execute `notebooks/sprint3_pln_alertas.ipynb` de cima para baixo (gera/atualiza `docs/relatorio_operacional_sprint3.md`).
5. Execute `notebooks/sprint4_pln_rag_2.ipynb` de cima para baixo (indexa os 3 manuais, roda a avaliação completa nas 20 perguntas de `data/qa_troubleshooting.csv`, exporta os julgamentos individuais em `docs/avaliacao_rag_detalhada.json` e `docs/avaliacao_rag_detalhada.csv` e executa os 3 cenários + teste fora de escopo).