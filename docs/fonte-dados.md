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

<span style="color:red">**Informe o link de onde a base foi baixada (Kaggle ou repositório da Microsoft) e a licença.**</span>

!!! warning "Dados sensíveis"
    Contas, IPs, dispositivos, URLs e arquivos já vêm **codificados como inteiros** na base
    GUIDE. Mesmo assim, a documentação não reproduz linhas individuais.

## Organização da origem

| Característica | Treino |
|:---|---:|
| Evidências (linhas) | 9.516.837 |
| Colunas | 45 |
| Alertas (`AlertId`) | 1.265.644 |
| Incidentes (`IncidentId`) | 466.151 |
| Organizações (`OrgId`) | 5.769 |
| Memória no pandas | 3,43 GB |
| Período | 20/11/2023 16:32 a 17/06/2024 14:45 (UTC) |

O teste cobre de 22/11/2023 a 17/06/2024 e, depois de limpo e agregado, tem **637.320
alertas**, sem nenhum incidente em comum com o treino.

## Grão e conteúdo

Cada linha é uma **evidência** (`Id`): uma entidade (conta, IP, arquivo, e-mail, processo
etc.) envolvida em um alerta. A hierarquia é:

```mermaid
flowchart LR
    E["Evidência<br/>9,5 mi linhas"] --> A["Alerta<br/>1,27 mi AlertId"]
    A --> I["Incidente<br/>466 mil IncidentId"]
    I --> O["Organização<br/>5.769 OrgId"]
```

!!! note "Chave do incidente"
    28,16% dos `IncidentId` aparecem em mais de uma organização; nenhum `AlertId` se repete
    entre organizações. Por isso o incidente é identificado por `OrgId` + `IncidentId` (coluna
    `grupo` no `Tema05_GUIDE_Triagem`).

A base não tem métricas aditivas: todas as colunas são identificadores, categorias, o instante
e o rótulo. As contagens e intervalos usados nos modelos são **derivados** (ver
[Preparação dos dados](preparacao.md)).

## Saídas gravadas no volume

| Arquivo | Gerado por | Conteúdo |
|:---|:---|:---|
| `dicionario.csv` | `00-dicionario-dados-ajustado` | Uma linha por coluna: descrição, valores, cardinalidade, % ausentes e tipo |
| `escala.csv` | `00-dicionario-dados-ajustado` | Ordem dos níveis de `IncidentGrade` (FP < BP < TP) |
| `eda/figuras/*.png` | `01-analise-exploratoria-ajustado` | Mais de 200 figuras da análise exploratória |
| `eda/tabelas/*.csv` | `01-analise-exploratoria-ajustado` | A tabela que originou cada figura (separador `;`, vírgula decimal) |

## Fluxo de dados no projeto

```mermaid
flowchart LR
    A["Volume databaseraw<br/>GUIDE_Train.csv / GUIDE_Test.csv"] --> B["00-dicionario-dados-ajustado<br/>dicionario.csv, escala.csv"]
    A --> C["01-analise-exploratoria-ajustado<br/>eda/figuras, eda/tabelas"]
    B --> C
    A --> D["Tema05_GUIDE_Triagem<br/>limpeza e agregação por alerta"]
    D --> E["Modelos e avaliação no teste"]
```

## Reprodução

1. Envie `GUIDE_Train.csv` e `GUIDE_Test.csv` para `/Volumes/mltrabalho/raw/databaseraw/`.
2. Execute os notebooks na ordem descrita em [Ambiente no Databricks](ambiente-databricks.md).
