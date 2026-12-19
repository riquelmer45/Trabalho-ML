# Ambiente no Databricks

A primeira versão do trabalho foi executada no **Databricks (Free Edition)**, com computação
**serverless**. Esta página lista o que existia no workspace e no catálogo em **12/12/2026**.

!!! info "O que mudou depois"
    Os notebooks 00 a 06 foram refeitos para a base GUIDE e executados no computador local. Ficam na
    pasta `notebooks/` do repositório e estão preparados para o Databricks: lá, gravam em
    `/Volumes/mltrabalho/processed/databaseprocessed`, separados dos dados brutos. O resultado
    principal do trabalho é o deles. Os notebooks listados abaixo são os do workspace.

## Workspace

Pasta compartilhada `ML Trabalho` (situação conferida em 12/12/2026):

```
ML Trabalho/
├── Tema05_GUIDE_Triagem                ← notebook principal do trabalho
├── 00-dicionario-dados-ajustado        ← dicionário de dados do GUIDE (versão atual)
├── 01-analise-exploratoria-ajustado    ← análise exploratória completa (versão atual)
├── 2-ajustes-dados-ajustado            ← ajustes de dados, em andamento (ainda não roda)
├── Trabalho de ML                      ← exploração inicial (substituída pelos notebooks acima)
├── src/                                ← módulos Python do template atualizado do professor
│   ├── __init__.py
│   ├── formatacao.py                   ← números no padrão brasileiro (br, br_pct, exibir_br)
│   ├── data/
│   ├── deployment/
│   └── model/
├── Template Atualizado Professor/
│   └── 03-preparacao                   ← template novo do professor, ainda não adaptado
└── Template Implementado/              ← primeira cópia do template
    ├── 00-dicionario-dados             ┐ versões anteriores dos notebooks -ajustado
    ├── 01-analise-exploratoria         ┘
    ├── 02-ajustes-dados                ┐
    ├── 03-preparacao                   │
    ├── 04-1-modelagem-classificacao    │ template ainda não adaptado
    ├── 04-2-modelagem-regressao        │ (descreve outra base: AIT Alert Data Set)
    ├── 04-3-modelagem-clusterizacao    │
    ├── 04-4-modelagem-deteccao-anomalia│
    ├── 05-avaliacao                    │
    └── 06-implantacao                  ┘
```

| Notebook | Situação | O que faz | Documentado em |
|:---|:---|:---|:---|
| `Tema05_GUIDE_Triagem` | **Usado** | Primeira olhada na base, investigação dos nulos, limpeza, agregação por alerta, cinco modelos de classificação e avaliação no teste | [Abordagem por alerta](abordagem-por-alerta.md) |
| `00-dicionario-dados-ajustado` | **Usado** | Descreve as 45 colunas (significado, tipo, cardinalidade, ausentes) e grava `dicionario.csv` e `escala.csv` | [Entendimento dos dados](entendimento-dados.md) |
| `01-analise-exploratoria-ajustado` | **Usado** | Análise univariada, bivariada, multivariada, ausentes, outliers, correlação, seleção de características e insights | [Análise exploratória](analise-exploratoria.md) |
| `2-ajustes-dados-ajustado` | **Em andamento** | Começo da adaptação do `02` do template: só o caminho de leitura foi trocado para `GUIDE_Train.csv`; a primeira execução falhou por tempo esgotado e o resto do código ainda é da base AIT | — |
| `Template Implementado/00` e `01` | Versão anterior | Mesmo código dos `-ajustado`; ficam como histórico | — |
| `Trabalho de ML` | Exploração inicial | Primeiros gráficos de nulos e V de Cramér; o conteúdo foi refeito e ampliado no `Tema05_GUIDE_Triagem` | — |
| `Template Implementado/02` a `06` e `Template Atualizado Professor/03-preparacao` | **Não usados** | Template para outra base (AIT). O `02` foi executado uma vez e falhou (`ModuleNotFoundError: rapidfuzz`) | — |

!!! note "Pasta `src`"
    A pasta `src/` do workspace traz o `formatacao.py` do template atualizado do professor, que
    os notebooks `02` importam (`from src.formatacao import br, br_pct, exibir_br`). Esse
    arquivo **não está** no repositório local, que é uma versão mais antiga do template. Os
    notebooks usados no trabalho não dependem dele: o `01-analise-exploratoria-ajustado`
    define as próprias funções de formatação.

### Alterações desde a revisão anterior (10/12/2026)

| Data | Alteração |
|:---|:---|
| 11/12/2026 | Criadas na raiz as cópias `00-dicionario-dados-ajustado` e `01-analise-exploratoria-ajustado`; o `01` foi reexecutado e o insight 2 passou a medir a consistência do rótulo no alerta (99,85%) e no incidente (20,8% misturados) |
| 11/12/2026 | Criado `2-ajustes-dados-ajustado` (adaptação do `02` iniciada, ainda sem sucesso) |
| 11/12/2026 | Adicionadas a pasta `src/` e a pasta `Template Atualizado Professor/` |
| 11/12/2026 | Tentativa de execução do `Template Implementado/02-ajustes-dados` (falhou) |
| — | `Tema05_GUIDE_Triagem`, volume de dados e schemas `bronze`/`silver`/`gold`: **sem alteração** |

## Dados no Unity Catalog

Catálogo `mltrabalho`, volume `raw.databaseraw`:

```
/Volumes/mltrabalho/raw/databaseraw/
├── GUIDE_Train.csv                  2,26 GB   base de treino (entrada)
├── GUIDE_Test.csv                   1,01 GB   base de teste (entrada)
├── GUIDE_Test_Queue_Rankings.csv  133,13 KB   não é usado
├── dicionario.csv                    5,14 KB   gerado pelo 00-dicionario-dados
├── escala.csv                          109 B   gerado pelo 00-dicionario-dados
└── eda/
    ├── figuras/                               gerado pelo 01-analise-exploratoria (mais de 200 PNG)
    └── tabelas/                               gerado pelo 01-analise-exploratoria (CSV de cada figura)
```

Os schemas `bronze`, `silver` e `gold` foram criados, mas estão vazios: nenhum notebook grava
tabelas neles. A base tratada do `Tema05_GUIDE_Triagem` existe apenas em memória durante a
execução. O catálogo `lakehouse_vertice`, que também aparece no workspace, foi criado em
outubro de 2026 para outro projeto e não é usado aqui.

## Fluxo entre os notebooks

```mermaid
flowchart LR
    A["GUIDE_Train.csv<br/>GUIDE_Test.csv"] --> B["00-dicionario-dados"]
    B --> C["dicionario.csv<br/>escala.csv"]
    A --> D["01-analise-exploratoria"]
    C --> D
    D --> E["eda/figuras<br/>eda/tabelas"]
    A --> F["Tema05_GUIDE_Triagem"]
    F --> G["alertas agregados<br/>(em memória)"]
    G --> H["5 modelos<br/>validação agrupada"]
    H --> I["Random Forest<br/>avaliação no teste"]
```

## Bibliotecas

| Notebook | Bibliotecas |
|:---|:---|
| `Tema05_GUIDE_Triagem` | pandas, numpy, matplotlib, seaborn, scipy, scikit-learn, LightGBM (`%pip install lightgbm seaborn`) |
| `00-dicionario-dados` | pandas, numpy |
| `01-analise-exploratoria` | pandas, numpy, matplotlib, seaborn, scipy, prince, circlify (`%pip install prince circlify seaborn`) |

## Como reproduzir a versão de 12/12/2026

1. Garanta que `GUIDE_Train.csv` e `GUIDE_Test.csv` estejam no volume
   `/Volumes/mltrabalho/raw/databaseraw/`.
2. Rode `00-dicionario-dados-ajustado`, que gera `dicionario.csv` e `escala.csv`.
3. Rode `01-analise-exploratoria-ajustado`, que lê o dicionário e a escala e grava as figuras e
   tabelas em `eda/`.
4. Rode `Tema05_GUIDE_Triagem` em ordem.

!!! note "Tempo e memória"
    A leitura do treino leva de 6 a 8 minutos e ocupa cerca de 3,4 GB em memória. Na última
    execução, a limpeza e a agregação levaram cerca de 4 minutos, a validação cruzada dos cinco
    modelos cerca de 7 minutos e o treino final cerca de 3 minutos.
