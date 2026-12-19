# Preparação do ambiente

Esta página reúne tudo o que é preciso para **rodar o projeto do zero**: contas, onde baixar
os dados, como montar o Databricks e como gerar esta documentação no computador.

!!! info "Onde cada parte roda"
    | Parte | Onde roda | Como |
    |:---|:---|:---|
    | Notebooks 00 a 06 | **Computador local** ou **Databricks** | Executar em ordem |
    | `Tema05_GUIDE_Triagem` | **Databricks** | Botão **Run all** |
    | Esta documentação (site e PDF) | **Computador local** | `uv run --only-group docs mkdocs ...` |

    Os notebooks 00 a 06 reconhecem onde estão rodando e ajustam os caminhos. A execução registrada
    nesta documentação foi a do computador local.

## O que é preciso

| Item | Para quê | Link |
|:---|:---|:---|
| Conta no Databricks Free Edition | Rodar os notebooks | <https://www.databricks.com/learn/free-edition> |
| Base Microsoft GUIDE | Dados do trabalho | <https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-prediction> |
| Git | Baixar o repositório | <https://git-scm.com/downloads> |
| uv | Ambiente Python da documentação | <https://docs.astral.sh/uv/getting-started/installation/> |
| Java (só para rodar local) | O Spark dos notebooks 02 e 03 | <https://adoptium.net/> |
| Google Chrome (opcional) | Gerar o PDF da documentação | <https://www.google.com/chrome/> |

## Parte 1: Databricks

### 1. Baixar os dados

[Baixe a base GUIDE](https://www.kaggle.com/api/v1/datasets/download/Microsoft/microsoft-security-incident-prediction) (zip, 538 MB) e descompacte. São usados dois arquivos:

| Arquivo | Tamanho |
|:---|--:|
| `GUIDE_Train.csv` | 2,26 GB |
| `GUIDE_Test.csv` | 1,01 GB |

### 2. Criar o catálogo, o schema e o volume

No Databricks, abra o **SQL Editor** (ou uma célula `%sql` de notebook) e rode:

```sql
CREATE CATALOG IF NOT EXISTS mltrabalho;
CREATE SCHEMA  IF NOT EXISTS mltrabalho.raw;
CREATE VOLUME  IF NOT EXISTS mltrabalho.raw.databaseraw;
```

Também dá para criar pela interface: **Catalog** → **+** → *Create catalog*, depois
*Create schema* e *Create volume*.

### 3. Enviar os arquivos para o volume

**Catalog** → `mltrabalho` → `raw` → `databaseraw` → **Upload to this volume**, e envie os
dois CSV. Ao final, os caminhos devem ser:

```
/Volumes/mltrabalho/raw/databaseraw/GUIDE_Train.csv
/Volumes/mltrabalho/raw/databaseraw/GUIDE_Test.csv
```

Esses caminhos estão fixos nos notebooks (`CAMINHO_TREINO` e `CAMINHO_TESTE` no
`Tema05_GUIDE_Triagem`). Se usar outro catálogo ou volume, altere essas constantes.

### 4. Importar os notebooks

**Workspace** → pasta de destino → **⋮** → **Import**, e importe os notebooks da pasta `notebooks/`
do repositório.

<span style="color:red">**O `Tema05_GUIDE_Triagem` ainda não está no repositório. Exporte-o do Databricks (⋮ → Export → IPython Notebook) e salve em `notebooks/`.**</span>

### 5. Computação

Use a computação **Serverless** (padrão do Free Edition): no topo do notebook, clique em
**Connect** e escolha *Serverless*. Não é preciso criar cluster.

As bibliotecas que não vêm no ambiente são instaladas pelo próprio notebook, na primeira
célula:

```python
# 01-analise-exploratoria
%pip install prince circlify seaborn

# 04-1, 05 e 06
%pip install lightgbm xgboost

# Tema05_GUIDE_Triagem
%pip install lightgbm seaborn
```

pandas, numpy, matplotlib, scipy e scikit-learn já vêm instalados.

### 6. Ordem de execução

| # | Notebook | Gera |
|:-:|:---|:---|
| 1 | `00-dicionario-dados-ajustado` | `dicionario.csv`, `escala.csv` |
| 2 | `01-analise-exploratoria-ajustado` | `eda/figuras/` e `eda/tabelas/` |
| 3 | `02_ajustes_dados_Ajustado` | `guide_train_tratado/` e `guide_test_tratado/` |
| 4 | `03_preparacao_Ajustado` | `incidentes_preparado.parquet` e o pré-processador |
| 5 | `04-1-modelagem-classificacao` | Modelo e métricas em `modelos/` |
| 6 | `05-avaliacao` | `modelos/politica_alarme.json` |
| 7 | `06-implantacao` | Exemplo de entrada e saída em `implantacao/` |

Execute em ordem: cada etapa usa arquivos gerados pelas anteriores. Os notebooks 04-1 e 05 têm a
opção `RAPIDO = True`, que usa 5% do treino para conferir se tudo funciona. O `Tema05_GUIDE_Triagem`
só depende dos CSV.

!!! warning "Memória"
    O treino ocupa cerca de 3,4 GB no pandas, e a limpeza cria uma cópia temporária. Se o
    notebook travar por falta de memória, reinicie o ambiente (**Connect** → *Reset*) e rode
    de novo a partir da seção 0.

### Rodar os notebooks no computador local

1. Baixe a base direto em `data/raw/`, a partir da raiz do repositório:

    ```powershell
    curl.exe -L --fail -o data/raw/guide.zip https://www.kaggle.com/api/v1/datasets/download/Microsoft/microsoft-security-incident-prediction
    tar.exe -xf data/raw/guide.zip -C data/raw
    Remove-Item data/raw/guide.zip
    ```

2. Instale o Java e as bibliotecas. `pyspark`, `pyarrow`, `lightgbm` e `xgboost` ainda não estão no
   `pyproject.toml`:

    ```powershell
    uv sync
    uv pip install pyspark pyarrow lightgbm xgboost
    ```

3. Abra o Jupyter **a partir da pasta `notebooks/`** e execute de 00 a 06. As saídas vão para
   `data/processed/`.

## Parte 2: Documentação no computador

### 1. Instalar o uv

No PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Feche e abra o terminal e confira com `uv --version`.

### 2. Baixar o repositório

```powershell
git clone https://github.com/riquelmer45/Trabalho-ML.git
cd Trabalho-ML
```

### 3. Instalar as dependências da documentação

```powershell
uv sync --only-group docs
```

O `uv` baixa sozinho o Python 3.12 (definido em `.python-version`) e instala MkDocs, o tema
Material e os plugins.

### 4. Ver o site

```powershell
uv run --only-group docs mkdocs serve
```

Abra <http://127.0.0.1:8000>. Alterações nos arquivos de `docs/` aparecem na hora. `Ctrl+C`
encerra.

### 5. Gerar o site estático e o PDF

```powershell
uv run --only-group docs mkdocs build
```

O site fica em `site/`, e a versão para impressão (com capa e sumário) em
`site/print_page/index.html`. Para transformar em PDF:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=20000 --print-to-pdf="$PWD\reports\documentacao.pdf" "file:///$($PWD -replace '\\','/')/site/print_page/index.html"
```

Outra forma: abra `site/print_page/index.html` no navegador e use **Ctrl+P** → *Salvar como
PDF*.

## Parte 3: Painel dos resultados

Não precisa da base nem dos notebooks: os dados do painel estão em `src/deployment/dados/`. Na raiz
do repositório, no PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install streamlit
.venv\Scripts\python -m streamlit run src/deployment/app.py
```

O painel abre em <http://localhost:8501>, e `Ctrl+C` encerra. Nas próximas vezes, basta o último
comando. Com o uv, use `uv run invoke app`.

Para **refazer os dados** depois de treinar outro modelo, é preciso ter as saídas dos notebooks 03 a
05 em `data/processed/` e o mesmo scikit-learn usado no treino:

```powershell
.venv\Scripts\python -m pip install scikit-learn==1.7.2 lightgbm pyarrow
.venv\Scripts\python src/deployment/gerar_dados.py
```

## Estrutura do repositório usada

```
Trabalho-ML/
├── notebooks/       notebooks 00 a 06
├── data/            dados brutos e processados (não vão para o repositório)
├── docs/            páginas desta documentação (Markdown)
│   └── imagens/     figuras usadas nas páginas
├── src/deployment/  painel Streamlit e os dados dele
├── tests/           testes do painel
├── mkdocs.yml       configuração do site (título, menu, tema)
├── pyproject.toml   dependências (grupo "docs" para a documentação)
├── uv.lock          versões exatas instaladas pelo uv
└── reports/         PDF gerado
```

A pasta `models/` vem do modelo da disciplina e não é usada neste trabalho.
