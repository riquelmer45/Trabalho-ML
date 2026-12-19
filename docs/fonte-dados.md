# Fonte de dados

Esta página descreve **de onde vêm os dados** do projeto: a origem, como ela está organizada
no Databricks, qual é o grão de cada registro e como a carga é reproduzida.

## Origem

A base é a **Microsoft GUIDE**, conjunto público de triagem de incidentes de segurança
publicado pela Microsoft: alertas reais de clientes do Microsoft Defender XDR, com os
identificadores codificados e cada incidente rotulado por analistas como `TruePositive`,
`BenignPositive` ou `FalsePositive`.

Os arquivos foram enviados para um volume do Unity Catalog:

```
/Volumes/mltrabalho/raw/databaseraw/
```

| Arquivo | Tamanho | Uso |
|:---|--:|:---|
| `GUIDE_Train.csv` | 2,26 GB | Treino, exploração e validação |
| `GUIDE_Test.csv` | 1,01 GB | Teste oficial, usado só na avaliação final |
| `GUIDE_Test_Queue_Rankings.csv` | 133,13 KB | Não é usado |

A base está no [Kaggle](https://www.kaggle.com/datasets/Microsoft/microsoft-security-incident-predictiongit).
<span style="color:red">**Informe a licença.**</span>

No computador local, os mesmos arquivos ficam em `data/raw/`, que não vai para o repositório.

!!! warning "Dados sensíveis"
    Contas, IPs, dispositivos, URLs e arquivos já vêm **codificados como inteiros** na base
    GUIDE. Mesmo assim, a documentação não reproduz linhas individuais.

## Organização da origem

| Característica | Treino |
|:---|---:|
| Evidências (linhas) | 9.516.837 |
| Colunas | 45 |
| Alertas (`AlertId`) | 1.265.644 |
| Incidentes (`OrgId` + `IncidentId`) | 730.778 |
| Organizações (`OrgId`) | 5.769 |
| Memória no pandas | 3,43 GB |
| Período | 20/11/2023 16:32 a 17/06/2024 14:45 (UTC) |

O teste cobre de 22/11/2023 a 17/06/2024 e tem 4.147.992 evidências em **303.220 incidentes**.
Nenhum incidente está nos dois arquivos, mas 257.060 alertas estão (ver
[Preparação](preparacao.md)).

## Grão e conteúdo

Cada linha é uma **evidência**: uma entidade (conta, IP, arquivo, e-mail, processo
etc.) envolvida em um alerta. A hierarquia é:

```mermaid
flowchart LR
    E["Evidência<br/>9,5 mi linhas"] --> A["Alerta<br/>1,27 mi AlertId"]
    A --> I["Incidente<br/>731 mil OrgId + IncidentId"]
    I --> O["Organização<br/>5.769 OrgId"]
```

!!! note "Chave do incidente"
    28,16% dos `IncidentId` aparecem em mais de uma organização; nenhum `AlertId` se repete
    entre organizações. Por isso o incidente é identificado por `OrgId` + `IncidentId`, que equivale
    à coluna `Id`. Um alerta pode estar em mais de um incidente da mesma organização.

A base não tem métricas aditivas: todas as colunas são identificadores, categorias, o instante
e o rótulo. As contagens e intervalos usados nos modelos são **derivados** (ver
[Preparação dos dados](preparacao.md)).

## Saídas geradas

Ficam na pasta de saída: `data/processed/` no computador local ou
`/Volumes/mltrabalho/processed/databaseprocessed` no Databricks.

| Arquivo | Gerado por | Conteúdo |
|:---|:---|:---|
| `dicionario.csv`, `escala.csv` | Notebook 00 | Descrição das 45 colunas e ordem das escalas |
| `eda/figuras/`, `eda/tabelas/` | Notebook 01 | 608 figuras e 620 tabelas da análise exploratória |
| `guide_train_tratado/`, `guide_test_tratado/` | Notebook 02 | Evidências tratadas |
| `incidentes.parquet`, `incidentes_preparado.parquet` | Notebook 03 | Uma linha por incidente |
| `modelos/` | Notebooks 04-1 e 05 | Modelo, métricas e política de alarme |
| `implantacao/` | Notebook 06 | Exemplo de entrada e saída do serviço |

## Fluxo de dados no projeto

```mermaid
flowchart LR
    A["GUIDE_Train.csv<br/>GUIDE_Test.csv"] --> B["00 · dicionário"]
    A --> C["01 · exploração"]
    B --> C
    A --> D["02 · ajustes"]
    D --> E["03 · preparação<br/>uma linha por incidente"]
    E --> F["04-1 · classificação"]
    F --> G["05 · avaliação<br/>e política de alarme"]
    G --> H["06 · implantação"]
```

## Reprodução

Siga a [Preparação do ambiente](preparacao-ambiente.md) e execute os notebooks de 00 a 06, em ordem.
