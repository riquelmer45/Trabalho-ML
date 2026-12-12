# Preparação dos dados

Esta página descreve **o que foi feito com os dados** entre a origem e os modelos. Toda a
preparação está na seção 3 do `Tema05_GUIDE_Triagem`. Os notebooks `02-ajustes-dados` e
`03-preparacao` do template **não** foram usados (ver [Ambiente no Databricks](ambiente-databricks.md)).

## Arquitetura

```mermaid
flowchart TD
    A["GUIDE_Train.csv / GUIDE_Test.csv<br/>volume databaseraw (imutável)"] -->|"pd.read_csv"| B
    B["train_raw / test_raw<br/>uma linha por evidência"] -->|"limpar()"| C
    C["evidências rotuladas e limpas"] -->|"agregar() + add_tecnicas()"| D
    D["alertas_train / alertas_test<br/>uma linha por alerta, 97 colunas"]
```

| Camada | Onde fica | Papel |
|:---|:---|:---|
| Bruta | `/Volumes/mltrabalho/raw/databaseraw/*.csv` | Cópia imutável da origem; toda execução parte dela |
| Evidência limpa | Memória (`limpar`) | Linhas rotuladas, colunas removidas, ausências declaradas |
| Alerta | Memória (`alertas_train`, `alertas_test`) | Uma linha por alerta, entrada dos modelos |

!!! note "Nada é gravado em disco"
    A base tratada só existe durante a execução. Reexecutar o notebook recria tudo a partir dos
    CSV, então a preparação é idempotente. Os schemas `bronze`, `silver` e `gold` do catálogo
    estão vazios.

## Regras de limpeza

Decisões da seção 3 do notebook, implementadas na função `limpar`:

| # | Regra | Motivo |
|:-:|:---|:---|
| 1 | Remover linhas sem `IncidentGrade` | Sem rótulo, a linha não treina nem avalia |
| 2 | Remover `ActionGrouped` e `ActionGranular` | **Vazamento**: são preenchidas depois da triagem |
| 3 | Remover `ResourceType`, `EmailClusterId`, `AntispamDirection` e `Roles` | Quase vazias (mais de 97% de nulos) |
| 4 | `ThreatFamily` vira a flag `tem_threat_family` | Quase vazia, mas a presença pode indicar ataque |
| 5 | `SuspicionLevel` e `LastVerdict` vazios viram `Nenhum` | O vazio significa "não avaliado" |
| 6 | Manter `MitreTechniques` | Base das técnicas mais frequentes; o nulo significa "nenhuma técnica" |
| 7 | Tratar o valor dominante de cada ID como ausente | É um placeholder de "não se aplica" (ver [Entendimento dos dados](entendimento-dados.md)) |

## Agregação por alerta

A função `agregar` transforma as evidências em **uma linha por alerta**, porque o rótulo é
consistente no alerta (99,84%) e não no incidente.

| Grupo de variáveis | Como é calculado |
|:---|:---|
| Identificação | `OrgId`, `IncidentId`, `Category`, `DetectorId`, `AlertTitle`, `MitreTechniques` (primeiro valor) e `Timestamp` (o menor) |
| Rótulo | `IncidentGrade` do **pior caso** no alerta (TP > BP > FP), para resolver os 0,16% conflitantes |
| Volume | `n_evidencias`, `n_tipos_entidade` |
| Suspeita | `susp_max` (Nenhum = 0, Suspicious = 1, Incriminated = 2), `threat_family` |
| Entidades reais | `n_IpAddress`, `n_AccountName`, `n_DeviceId`, `n_Url`, `n_FileName`, `n_Sha256`: contagem de evidências com valor real, sem o placeholder |
| Composição | Contagens por `EntityType` (`ent_*`), por `EvidenceRole` (`role_*`) e por `LastVerdict` (`verdict_*`) |
| Tempo | `hora`, `dia_semana` |
| Contexto do incidente | `ordem_no_incidente`, `seg_desde_anterior`, `primeiro_alerta`, calculados **só com alertas anteriores**, sem olhar o futuro |
| Técnicas | `n_tecnicas` e uma coluna `tec_*` para cada uma das 30 técnicas MITRE mais frequentes no treino |
| Grupo | `grupo` = `OrgId` + `IncidentId`, usado na validação |

## Conferências

- **Ordinais mapeadas:** a seção 3.2 confere que todos os valores de `SuspicionLevel`
  (Suspicious, Incriminated e vazio) têm posição em `ORD_SUSP`. Resultado: nenhum valor ficou
  sem ordem.
- **Escala do alvo:** o `00-dicionario-dados-ajustado` confere que todo valor de `IncidentGrade` está
  em `escala.csv`.
- **Tamanho após a agregação:** o treino ficou com **1.248.789 alertas × 97 colunas**, com
  distribuição de 43,1% TP, 36,7% BP e 20,2% FP.
- **Treino e teste separados:** o teste é preparado com os mesmos placeholders e as mesmas 30
  técnicas aprendidos no treino, e as colunas são alinhadas às do treino. Resultado: **637.320
  alertas** no teste e **nenhum incidente em comum** com o treino.

## Variáveis do modelo

Seção 3.5 do notebook:

- **Fora do modelo:** `OrgId`, `IncidentId`, `grupo`, `Timestamp`, `MitreTechniques` (já
  representada pelas colunas `tec_*`), `grade_ord` e `IncidentGrade`.
- **Categóricas (3):** `Category`, `DetectorId` e `AlertTitle`. O `OrgId` fica de fora
  (`USAR_ORGID = False`) para o modelo não decorar o "jeito" de cada organização.
- **Numéricas (87):** todas as demais colunas agregadas.

## Tratamento de outliers

Os valores extremos são **legítimos**: alertas com milhares de evidências são rajadas reais (a
razão variância/média de evidências por alerta é 98). Eles são mantidos. Os modelos de árvore
não são sensíveis à escala, a Regressão Logística recebe as numéricas padronizadas e o Naive
Bayes as recebe discretizadas em quantis.

## Reprodução

Execute as seções 0 a 3 do `Tema05_GUIDE_Triagem`. A limpeza cria uma cópia filtrada da base,
então por alguns segundos há duas versões na memória. Se o Databricks ficar sem memória nesse
ponto, é preciso usar uma computação com mais RAM.
