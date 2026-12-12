# Preparação do ambiente

Esta página reúne tudo o que é preciso para **rodar o projeto do zero**: contas, onde baixar
os dados, como montar o Databricks e como gerar esta documentação no computador.

!!! info "Onde cada parte roda"
    | Parte | Onde roda | Como |
    |:---|:---|:---|
    | Notebooks do trabalho (dicionário, EDA, modelos) | **Databricks** | Botão **Run all** em cada notebook |
    | Esta documentação (site e PDF) | **Computador local** | `uv run --only-group docs mkdocs ...` |

    O código de Machine Learning **não** roda com `uv run python arquivo.py`: ele está nos
    notebooks do Databricks, e não em arquivos `.py` do repositório. O `uv` só é usado aqui
    para a documentação.

## O que é preciso

| Item | Para quê | Link |
|:---|:---|:---|
| Conta no Databricks Free Edition | Rodar os notebooks | <https://www.databricks.com/learn/free-edition> |
| Base Microsoft GUIDE | Dados do trabalho | <https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-predictiongit> |
| Git | Baixar o repositório | <https://git-scm.com/downloads> |
| uv | Ambiente Python da documentação | <https://docs.astral.sh/uv/getting-started/installation/> |
| Google Chrome (opcional) | Gerar o PDF da documentação | <https://www.google.com/chrome/> |

## Parte 1: Databricks

### 1. Baixar os dados

Baixe a base GUIDE e descompacte. São usados dois arquivos:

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

**Workspace** → pasta de destino → **⋮** → **Import**, e importe:

- `00-dicionario-dados-ajustado`
- `01-analise-exploratoria-ajustado`
- `Tema05_GUIDE_Triagem`

Use as versões da raiz da pasta `ML Trabalho` (com sufixo `-ajustado`), que são as mais recentes.

<span style="color:red">**Os notebooks ainda não estão no repositório. Exporte-os do Databricks (⋮ → Export → IPython Notebook) e salve em `notebooks/` para que outra pessoa consiga importar.**</span>

### 5. Computação

Use a computação **Serverless** (padrão do Free Edition): no topo do notebook, clique em
**Connect** e escolha *Serverless*. Não é preciso criar cluster.

As bibliotecas que não vêm no ambiente são instaladas pelo próprio notebook, na primeira
célula:

```python
# 01-analise-exploratoria
%pip install prince circlify seaborn

# Tema05_GUIDE_Triagem
%pip install lightgbm seaborn
```

pandas, numpy, matplotlib, scipy e scikit-learn já vêm instalados.

### 6. Ordem de execução

| # | Notebook | Gera | Tempo aproximado |
|:-:|:---|:---|:---|
| 1 | `00-dicionario-dados-ajustado` | `dicionario.csv`, `escala.csv` no volume | alguns minutos |
| 2 | `01-analise-exploratoria-ajustado` | `eda/figuras/` e `eda/tabelas/` no volume | dezenas de minutos |
| 3 | `Tema05_GUIDE_Triagem` | Modelos e métricas (em memória) | cerca de 25 minutos |

O `01` depende dos arquivos gerados pelo `00`. O `Tema05_GUIDE_Triagem` só depende dos CSV.

!!! warning "Memória"
    O treino ocupa cerca de 3,4 GB no pandas, e a limpeza cria uma cópia temporária. Se o
    notebook travar por falta de memória, reinicie o ambiente (**Connect** → *Reset*) e rode
    de novo a partir da seção 0.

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

## Estrutura do repositório usada

```
Trabalho-ML/
├── docs/            páginas desta documentação (Markdown)
│   └── imagens/     figuras usadas nas páginas
├── mkdocs.yml       configuração do site (título, menu, tema)
├── pyproject.toml   dependências (grupo "docs" para a documentação)
├── uv.lock          versões exatas instaladas pelo uv
└── reports/         PDF gerado
```

As pastas `src/`, `tests/`, `data/`, `models/` e o arquivo `tasks.py` vêm do modelo da
disciplina e não são usados neste trabalho, porque todo o processamento acontece no
Databricks.
