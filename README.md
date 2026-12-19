# Tema 05 · Triagem de incidentes no SOC (Microsoft GUIDE)

Centros de operações de segurança (SOC) recebem mais alertas do que conseguem investigar. Cada
incidente precisa ser triado por um analista, que decide se ele é uma **ameaça real**
(`TruePositive`), uma **atividade legítima que acionou a detecção** (`BenignPositive`) ou um
**alarme falso** (`FalsePositive`). Descartar um ataque real como alarme falso é o erro mais
caro.

Este trabalho da disciplina de Machine Learning usa a base pública **Microsoft GUIDE** para
treinar modelos que classificam cada incidente nessas três classes, **protegendo principalmente
os `TruePositive`**, seguindo a metodologia **CRISP-DM**. Os notebooks são feitos para rodar no
computador local e no **Databricks**.

## Objetivos e resultados-chave

- **Conhecer a base e sua qualidade**
    - Descrever as 45 colunas: significado, tipo, cardinalidade e % de ausentes.
    - Verificar em que nível o rótulo é consistente (evidência, alerta ou incidente).
    - Investigar os nulos e os valores "placeholder" nas colunas de ID.
    - Fazer as análises univariada, bivariada, multivariada, de outliers e de correlação.
- **Classificar o grau de cada incidente**
    - Agregar as evidências em uma linha por incidente, sem vazamento de dados.
    - Comparar cinco modelos com validação que respeita o tempo.
    - Superar a referência (classe majoritária) em F1 macro.
- **Proteger os ataques reais**
    - Medir o recall de `TruePositive` e analisar o erro "ataque real previsto como alarme
      falso".
    - Definir uma política de alarme que mantenha pelo menos 90% dos ataques na fila do analista.

### Resultado

| Modelo | F1 macro (validação pelo tempo) |
|:---|:-:|
| XGBoost | 0,680 ± 0,025 |
| **LightGBM** (escolhido) | **0,680 ± 0,027** |
| Random Forest | 0,680 ± 0,031 |
| Regressão Logística | 0,638 ± 0,025 |
| Naive Bayes categórico | 0,549 ± 0,031 |

Os três primeiros empatam, e o LightGBM é o mais rápido deles. No teste oficial (303.220
incidentes), chegou a **F1 macro de 0,692** (a referência faz 0,219). Com a política de alarme,
**47,8% dos incidentes saem da fila** do analista e **91,9% dos ataques** continuam nela.

Uma primeira modelagem, por **alerta**, chegou a F1 macro de 0,796, mas não é comparável: cerca de
40% dos alertas do teste também estão no treino. Ela está em
[`docs/abordagem-por-alerta.md`](docs/abordagem-por-alerta.md).

## Dados

| Item | Valor |
|:---|:---|
| Base | Microsoft GUIDE (`GUIDE_Train.csv` e `GUIDE_Test.csv`) |
| Treino | 9.516.837 evidências, 1.265.644 alertas, 730.778 incidentes, 5.769 organizações |
| Período | 20/11/2023 a 17/06/2024 |
| Alvo | `IncidentGrade`: `TruePositive`, `BenignPositive`, `FalsePositive` |
| Local | `data/raw/` ou, no Databricks, `/Volumes/mltrabalho/raw/databaseraw/` |

Os arquivos de dados (3,3 GB) não ficam no repositório.

### Baixar a base

**[⬇ Baixar a base GUIDE (zip, 538 MB)](https://www.kaggle.com/api/v1/datasets/download/Microsoft/microsoft-security-incident-prediction)** · [Página no Kaggle](https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-prediction)

O link salva o zip na pasta de downloads do navegador; depois, extraia os CSV em `data/raw/`. Para
baixar direto na pasta certa, rode os comandos abaixo na raiz do repositório:

**Windows (PowerShell):**

```powershell
curl.exe -L --fail -o data/raw/guide.zip https://www.kaggle.com/api/v1/datasets/download/Microsoft/microsoft-security-incident-prediction
tar.exe -xf data/raw/guide.zip -C data/raw
Remove-Item data/raw/guide.zip
```

**Linux ou macOS:**

```bash
curl -L --fail -o data/raw/guide.zip https://www.kaggle.com/api/v1/datasets/download/Microsoft/microsoft-security-incident-prediction
unzip data/raw/guide.zip -d data/raw
rm data/raw/guide.zip
```

## Conteúdo

Os notebooks estão em [`notebooks/`](notebooks/):

| Notebook | O que faz |
|:---|:---|
| `00-dicionario-dados-ajustado` | Dicionário das 45 colunas e conferência da chave do incidente |
| `01-analise-exploratoria-ajustado` | Análise exploratória completa, com 13 insights |
| `02_ajustes_dados_Ajustado` | Tratamento do treino e do teste e verificação de vazamento |
| `03_preparacao_Ajustado` | Uma linha por incidente, blocos de tempo e escalonamento |
| `04-1-modelagem-classificacao` | Cinco modelos, validação pelo tempo e teste |
| `05-avaliacao` | Intervalos de confiança, política de alarme e metas |
| `06-implantacao` | Serviço, fila do analista e monitoramento, em simulação |

O `Tema05_GUIDE_Triagem`, da abordagem por alerta, está só no workspace do Databricks, na pasta
`ML Trabalho`.

A documentação completa, com uma página por fase do CRISP-DM, está em [`docs/`](docs/) e em
PDF em [`reports/documentacao.pdf`](reports/documentacao.pdf).

## Utilização

### Rodar o trabalho

1. [Baixe a base GUIDE](#baixar-a-base) e coloque `GUIDE_Train.csv` e `GUIDE_Test.csv` em `data/raw/` ou, no
   Databricks, no volume `mltrabalho.raw.databaseraw`.
2. Execute os notebooks de 00 a 06, em ordem. Eles reconhecem o ambiente e ajustam os caminhos.

As dependências e o passo a passo de cada ambiente estão em
[`docs/preparacao-ambiente.md`](docs/preparacao-ambiente.md).

### Abrir o painel dos resultados

O painel mostra as métricas, a fila do analista e o efeito de mudar o corte de alarme. Os dados dele
já estão no repositório: não é preciso baixar a base nem rodar os notebooks. Com o Python 3.12
instalado, na raiz do repositório (Windows):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install streamlit
.venv\Scripts\python -m streamlit run src/deployment/app.py
```

O painel abre em <http://localhost:8501>. Quem usa o uv pode rodar `uv run invoke app`.

### Ver a documentação (computador local)

É preciso ter o [uv](https://docs.astral.sh/uv/getting-started/installation/). O uv instala
sozinho o Python 3.12, a versão fixada em [`.python-version`](.python-version).

```bash
# Instalar as dependências da documentação
uv sync --only-group docs

# Abrir o site em http://127.0.0.1:8000
uv run --only-group docs mkdocs serve

# Gerar o site estático em site/
uv run --only-group docs mkdocs build
```

O passo a passo completo, com a geração do PDF, está em
[`docs/preparacao-ambiente.md`](docs/preparacao-ambiente.md).

## Desenvolvedores

- [Riquelmer Modesto](https://github.com/riquelmer45) - Orquestração do time, analise e resisão.
- William Silva    - Tratamento e preparação dos dados
- Carlos Eduardo    - Analise e desempenho dos modelos
- David Wanderley    - Documentação

## Organização de diretórios

```
.
├── docs/                   # Documentação do projeto (MkDocs), uma página por fase do CRISP-DM
│   └── imagens/            # Figuras usadas nas páginas
├── reports/
│   └── documentacao.pdf    # Documentação completa em PDF
├── notebooks/              # Notebooks 00 a 06
├── data/                   # Dados brutos e processados (fora do repositório)
├── src/deployment/         # Painel Streamlit (app.py) e os dados dele
├── tests/                  # Testes do painel
├── tasks.py                # Atalhos do invoke (painel, documentação, testes)
├── models/                 # Pasta do template da disciplina, não usada
├── mkdocs.yml              # Configuração do site de documentação
├── pyproject.toml          # Dependências (grupo "docs" para a documentação)
├── uv.lock                 # Versões exatas instaladas pelo uv
├── .python-version         # Versão do Python usada pelo uv
├── LICENSE                 # Licença do projeto
└── README.md               # Este arquivo
```

Repositório criado a partir do template de projetos de ciência de dados da disciplina.
