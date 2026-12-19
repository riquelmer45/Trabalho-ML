# Abordagem por alerta (Tema05_GUIDE_Triagem)

Esta página registra a **primeira modelagem do projeto**, feita no Databricks no notebook
`Tema05_GUIDE_Triagem`, que classifica cada **alerta**. O resultado principal do trabalho é o dos
notebooks 00 a 06, que classificam o **incidente** (ver [Modelagem](modelagem.md) e
[Avaliação](avaliacao.md)).

!!! warning "Como ler estes resultados"
    - **Alertas repetidos:** 257.060 alertas aparecem no treino e no teste, cerca de 40% dos
      637.320 alertas do teste, quase sempre com o mesmo rótulo. Não há incidente em comum, mas o
      F1 macro de 0,796 tende a ser otimista.
    - **Consistência do rótulo:** a escolha do alerta partiu de medir os incidentes só por
      `IncidentId`, que se repete entre organizações. Com `OrgId` + `IncidentId`, nenhum incidente
      tem rótulo conflitante (ver [Entendimento dos dados](entendimento-dados.md)).

## Preparação

### Arquitetura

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

### Regras de limpeza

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

### Agregação por alerta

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

### Conferências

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

### Variáveis do modelo

Seção 3.5 do notebook:

- **Fora do modelo:** `OrgId`, `IncidentId`, `grupo`, `Timestamp`, `MitreTechniques` (já
  representada pelas colunas `tec_*`), `grade_ord` e `IncidentGrade`.
- **Categóricas (3):** `Category`, `DetectorId` e `AlertTitle`. O `OrgId` fica de fora
  (`USAR_ORGID = False`) para o modelo não decorar o "jeito" de cada organização.
- **Numéricas (87):** todas as demais colunas agregadas.

### Tratamento de outliers

Os valores extremos são **legítimos**: alertas com milhares de evidências são rajadas reais (a
razão variância/média de evidências por alerta é 98). Eles são mantidos. Os modelos de árvore
não são sensíveis à escala, a Regressão Logística recebe as numéricas padronizadas e o Naive
Bayes as recebe discretizadas em quantis.

### Reprodução

Execute as seções 0 a 3 do `Tema05_GUIDE_Triagem`. A limpeza cria uma cópia filtrada da base,
então por alguns segundos há duas versões na memória. Se o Databricks ficar sem memória nesse
ponto, é preciso usar uma computação com mais RAM.

## Modelagem

### Problema

Classificar cada **alerta** como `TruePositive`, `BenignPositive` ou `FalsePositive`,
protegendo principalmente os `TruePositive`. Isso corresponde aos objetivos 2 e 3 dos
[critérios de sucesso](criterios-sucesso.md).

### Unidade de análise

Um registro por **alerta** (`alertas_train`: 1.248.789 alertas; `alertas_test`: 637.320).

O rótulo é consistente em 99,84% dos alertas, mas só em 78,5% dos incidentes. Trabalhar por
evidência faria alertas com milhares de evidências dominarem o treino, e as evidências do mesmo
alerta, todas com o mesmo rótulo, apareceriam dos dois lados da validação.

### Variáveis

| Origem | Variáveis | Observação |
|:---|:---|:---|
| Alerta | `Category`, `DetectorId`, `AlertTitle` | As 3 categóricas |
| Composição das evidências | `n_evidencias`, `n_tipos_entidade`, `ent_*`, `role_*`, `verdict_*` | Contagens por tipo de entidade, papel e veredito |
| Entidades reais | `n_IpAddress`, `n_AccountName`, `n_DeviceId`, `n_Url`, `n_FileName`, `n_Sha256` | Sem os placeholders |
| Suspeita | `susp_max`, `threat_family` | Ordinal e flag |
| Técnicas MITRE | `n_tecnicas`, `tec_*` (30 técnicas mais frequentes) | Aprendidas só no treino |
| Tempo e contexto | `hora`, `dia_semana`, `ordem_no_incidente`, `seg_desde_anterior`, `primeiro_alerta` | Só com alertas anteriores do incidente |

Ao todo são **87 numéricas e 3 categóricas**. Os detalhes estão na seção de preparação, acima.

#### Pré-processamento

Cada algoritmo recebe os dados no formato que aceita:

| Algoritmo | Numéricas | Categóricas |
|:---|:---|:---|
| Regressão Logística multinomial | Padronizadas (`StandardScaler`) | Top 50 + "Outros", depois one-hot |
| Naive Bayes categórico | Discretizadas em 5 faixas por quantil | Top 50 + "Outros" como códigos inteiros |
| Random Forest | Como estão | Top 50 + "Outros" como códigos inteiros |
| LightGBM | Como estão | Top 50 + "Outros" como códigos inteiros |

O **`TopNCodificador`** é um transformador próprio (seção 4.1). Ele mantém as 50 categorias
mais frequentes de cada coluna e transforma as raras ou nunca vistas no código "Outros". O
Top N é aprendido **dentro de cada fold de treino**, então não vaza informação da validação.

### Técnica

```mermaid
flowchart LR
    A["alertas<br/>87 numéricas + 3 categóricas"] --> B["ColumnTransformer<br/>escala / quantis / Top N"]
    B --> C["classificador"]
    C --> D["TP / BP / FP"]
```

Cinco pipelines do scikit-learn (seção 4.2):

| Modelo | Configuração |
|:---|:---|
| Baseline | `DummyClassifier(strategy="most_frequent")`: sempre a classe mais comum |
| Regressão Logística | `max_iter=1000`, `class_weight="balanced"` |
| Naive Bayes categórico | `CategoricalNB`, com numéricas discretizadas |
| Random Forest | 200 árvores, `min_samples_leaf=5`, `class_weight="balanced_subsample"` |
| LightGBM | 400 árvores, `learning_rate=0.05`, `num_leaves=63`, `class_weight="balanced"` |

As classes são ponderadas (`balanced`) em todos os modelos que aceitam pesos, para compensar
o desbalanceamento.

### Avaliação do modelo

| Métrica | Leitura |
|:---|:---|
| **F1 macro** | Maior é melhor. Média do F1 das três classes, com o mesmo peso para cada uma. É o critério de escolha. |
| **Recall `TruePositive`** | Maior é melhor. Fração dos ataques reais que o modelo reconhece. |
| Acurácia | Maior é melhor, mas engana: o baseline já parece razoável chutando sempre a mesma classe. |

**Desenho do experimento (seção 4.3):**

- **Validação cruzada agrupada:** `GroupKFold` com 3 folds, agrupando pela coluna `grupo`
  (`OrgId` + `IncidentId`). Todos os alertas de um incidente ficam no mesmo fold.
- **Amostra:** para comparar mais rápido, 30% dos incidentes (`FRACAO_INCIDENTES = 0.3`), o que
  dá 368.963 alertas de 188.632 incidentes. O notebook recomenda usar 1.0 na versão final.
- **Escolha:** o modelo com maior F1 macro médio é retreinado no treino completo e avaliado
  **uma única vez** no teste oficial.

#### Resultado da validação

| Modelo | F1 macro (média ± desvio, 3 folds) |
|:---|:-:|
| **Random Forest** | **0,783 ± 0,002** |
| LightGBM | 0,778 ± 0,009 |
| Regressão Logística | 0,738 ± 0,008 |
| Naive Bayes categórico | 0,719 ± 0,005 |
| Baseline (classe majoritária) | 0,199 ± 0,004 |

!!! warning "Ressalva de métrica"
    O baseline tem F1 macro de 0,199 porque acerta só a classe majoritária e erra as outras
    duas. A acurácia dele parece aceitável, e esse contraste justifica usar F1 macro e recall
    de `TruePositive`. Random Forest e LightGBM ficam próximos (diferença de 0,005, dentro de
    um desvio do LightGBM). O Random Forest venceu e é mais estável entre os folds.

### Interpretação do resultado

A seção 4.5 plota as **20 variáveis mais importantes** do Random Forest
(`feature_importances_`).
<span style="color:red">**Liste aqui as variáveis do topo do gráfico "Top 20 variáveis · Random Forest".**</span>

### Saídas

| Artefato | Onde fica |
|:---|:---|
| Tabela `comparacao` (F1 macro, recall TP, acurácia e tempo de cada modelo) | Memória do notebook (seção 4.3) |
| Gráfico "F1 macro na validação agrupada" | Saída da célula da seção 4.3 |
| `modelo_final` (Random Forest treinado) | Memória do notebook; **não é salvo** em disco nem registrado no MLflow |

## Avaliação

### Resultado no teste oficial

Seção 4.4 do `Tema05_GUIDE_Triagem`. O **Random Forest** foi treinado nos 1.248.789 alertas
de treino e avaliado **uma única vez** nos 637.320 alertas de `GUIDE_Test.csv`.

| Métrica | Valor |
|:---|--:|
| **F1 macro** | **0,796** |
| **Recall `TruePositive`** | **0,831** |
| Acurácia | 0,817 |

| Classe | Precisão | Recall | F1 | Alertas no teste |
|:---|--:|--:|--:|--:|
| `FalsePositive` | 0,706 | 0,722 | 0,714 | 120.641 |
| `BenignPositive` | 0,740 | 0,851 | 0,792 | 218.759 |
| `TruePositive` | 0,943 | 0,831 | 0,884 | 297.920 |
| Média macro | 0,796 | 0,801 | 0,796 | 637.320 |
| Média ponderada | 0,829 | 0,817 | 0,820 | 637.320 |

**Leitura:**

- O F1 macro do teste (0,796) ficou próximo ao da validação (0,783). O modelo generaliza para
  incidentes que não viu.
- **`TruePositive` é a classe mais bem resolvida:** quando o modelo diz que é ataque, acerta
  94,3% das vezes, e reconhece 83,1% dos ataques reais. Cerca de 16,9% dos ataques reais
  (aproximadamente 50 mil alertas) são previstos como `BenignPositive` ou `FalsePositive`.
- **`FalsePositive` é a classe mais difícil** (F1 0,714), confundida principalmente com
  `BenignPositive`. As duas são "não ataque", e esse erro custa menos ao SOC.

!!! warning "A célula mais importante da matriz de confusão"
    O notebook destaca a célula **real `TruePositive` → previsto `FalsePositive`**: ataques
    reais descartados como alarme falso.
    <span style="color:red">**Copie da matriz de confusão (seção 4.4) a contagem e a proporção dessa célula.**</span>

### Revisão do processo

- **O que funcionou:**
    - Verificar nos dados em que nível o rótulo é consistente, em vez de confiar na
      documentação.
    - Validação agrupada por incidente.
    - Teste guardado até o fim.
    - Pipelines com o pré-processamento dentro do fold.
    - Coluna de ruído no V de Cramér para mostrar o efeito da cardinalidade.
- **O que atrasou:** a base tem 3,4 GB em memória. A leitura leva até 8 minutos e a limpeza
  exige memória para duas cópias.
- **O que foi esquecido ou ficou pela metade:**
    - A validação usou 30% dos incidentes, e não a base inteira.
    - A validação não separa organizações.
    - O modelo final não foi salvo.
    - Os notebooks `02` a `06` do template ficaram no workspace sem adaptação.
