# Tema 05 · Triagem de incidentes no SOC (Microsoft GUIDE)

Centros de operações de segurança (SOC) recebem mais alertas do que conseguem investigar. Cada
incidente precisa ser triado por um analista, que decide se ele é uma **ameaça real**
(`TruePositive`), uma **atividade legítima que acionou a detecção** (`BenignPositive`) ou um
**alarme falso** (`FalsePositive`). Descartar um ataque real como alarme falso é o erro mais
caro.

Este trabalho da disciplina de Machine Learning usa a base pública **Microsoft GUIDE** para
treinar modelos que classificam cada alerta nessas três classes, **protegendo principalmente
os `TruePositive`**. Todo o processamento foi feito no **Databricks**, seguindo a metodologia
**CRISP-DM**.

## Objetivos e resultados-chave

- **Conhecer a base e sua qualidade**
    - Descrever as 45 colunas: significado, tipo, cardinalidade e % de ausentes.
    - Verificar em que nível o rótulo é consistente (evidência, alerta ou incidente).
    - Investigar os nulos e os valores "placeholder" nas colunas de ID.
    - Fazer as análises univariada, bivariada, multivariada, de outliers e de correlação.
- **Classificar o grau de cada alerta**
    - Agregar as evidências em uma linha por alerta, sem vazamento de dados.
    - Comparar cinco modelos com validação cruzada agrupada por incidente (`GroupKFold`).
    - Superar o modelo de referência (classe majoritária) em F1 macro.
- **Proteger os ataques reais**
    - Medir o recall de `TruePositive` e analisar o erro "ataque real previsto como alarme
      falso".

### Resultado

| Modelo | F1 macro (validação) |
|:---|:-:|
| **Random Forest** | **0,783** |
| LightGBM | 0,778 |
| Regressão Logística | 0,738 |
| Naive Bayes categórico | 0,719 |
| Referência (classe majoritária) | 0,199 |

O Random Forest, avaliado no teste oficial (637.320 alertas), chegou a **F1 macro de 0,796**,
**recall de `TruePositive` de 0,831** e **precisão de `TruePositive` de 0,943**.

## Dados

| Item | Valor |
|:---|:---|
| Base | Microsoft GUIDE (`GUIDE_Train.csv` e `GUIDE_Test.csv`) |
| Treino | 9.516.837 evidências, 1.265.644 alertas, 466.151 incidentes, 5.769 organizações |
| Período | 20/11/2023 a 17/06/2024 |
| Alvo | `IncidentGrade`: `TruePositive`, `BenignPositive`, `FalsePositive` |
| Local no Databricks | `/Volumes/mltrabalho/raw/databaseraw/` |

Os arquivos de dados (3,3 GB) não ficam no repositório.

## Conteúdo

Os notebooks estão no workspace do Databricks, na pasta `ML Trabalho`:

| Notebook | O que faz |
|:---|:---|
| `00-dicionario-dados-ajustado` | Dicionário das 45 colunas; grava `dicionario.csv` e `escala.csv` no volume |
| `01-analise-exploratoria-ajustado` | Análise exploratória completa; grava mais de 200 figuras e tabelas em `eda/` e gera 10 insights |
| `Tema05_GUIDE_Triagem` | Notebook principal: investigação dos nulos, limpeza, agregação por alerta, cinco modelos, validação agrupada e avaliação no teste |
| `2-ajustes-dados-ajustado` | Adaptação do notebook de ajustes do template, em andamento |

A documentação completa, com uma página por fase do CRISP-DM, está em [`docs/`](docs/) e em
PDF em [`reports/documentacao.pdf`](reports/documentacao.pdf).

## Utilização

### Rodar o trabalho (Databricks)

1. Crie uma conta no [Databricks Free Edition](https://www.databricks.com/learn/free-edition).
2. Crie o catálogo, o schema e o volume:

    ```sql
    CREATE CATALOG IF NOT EXISTS mltrabalho;
    CREATE SCHEMA  IF NOT EXISTS mltrabalho.raw;
    CREATE VOLUME  IF NOT EXISTS mltrabalho.raw.databaseraw;
    ```

3. Envie `GUIDE_Train.csv` e `GUIDE_Test.csv` para o volume `mltrabalho.raw.databaseraw`.
4. Importe os notebooks e rode, nesta ordem, com computação **Serverless**:
   `00-dicionario-dados-ajustado` → `01-analise-exploratoria-ajustado` →
   `Tema05_GUIDE_Triagem`.

As bibliotecas que faltam (`lightgbm`, `prince`, `circlify`) são instaladas pelos próprios
notebooks com `%pip install`.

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

- [Riquelmer Modesto](https://github.com/riquelmer45)
- William Silva
- Carlos Eduardo
- David Wanderley

## Organização de diretórios

```
.
├── docs/                   # Documentação do projeto (MkDocs), uma página por fase do CRISP-DM
│   └── imagens/            # Figuras usadas nas páginas
├── reports/
│   └── documentacao.pdf    # Documentação completa em PDF
├── data/, models/,         # Pastas do template da disciplina, não usadas:
│   notebooks/, src/,       # o processamento acontece no Databricks
│   tests/, tasks.py
├── mkdocs.yml              # Configuração do site de documentação
├── pyproject.toml          # Dependências (grupo "docs" para a documentação)
├── uv.lock                 # Versões exatas instaladas pelo uv
├── .python-version         # Versão do Python usada pelo uv
├── LICENSE                 # Licença do projeto
└── README.md               # Este arquivo
```

Repositório criado a partir do template de projetos de ciência de dados da disciplina.
