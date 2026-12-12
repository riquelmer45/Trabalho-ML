# Modelagem dos dados

Esta página descreve o desenho do experimento de modelagem executado na seção 4 do
`Tema05_GUIDE_Triagem`. Os notebooks `04-1` a `04-4` do template **não** foram usados.

## Problema

Classificar cada **alerta** como `TruePositive`, `BenignPositive` ou `FalsePositive`,
protegendo principalmente os `TruePositive`. Isso corresponde aos objetivos 2 e 3 dos
[critérios de sucesso](criterios-sucesso.md).

## Unidade de análise

Um registro por **alerta** (`alertas_train`: 1.248.789 alertas; `alertas_test`: 637.320).

O rótulo é consistente em 99,84% dos alertas, mas só em 78,5% dos incidentes. Trabalhar por
evidência faria alertas com milhares de evidências dominarem o treino, e as evidências do mesmo
alerta, todas com o mesmo rótulo, apareceriam dos dois lados da validação.

## Variáveis

| Origem | Variáveis | Observação |
|:---|:---|:---|
| Alerta | `Category`, `DetectorId`, `AlertTitle` | As 3 categóricas |
| Composição das evidências | `n_evidencias`, `n_tipos_entidade`, `ent_*`, `role_*`, `verdict_*` | Contagens por tipo de entidade, papel e veredito |
| Entidades reais | `n_IpAddress`, `n_AccountName`, `n_DeviceId`, `n_Url`, `n_FileName`, `n_Sha256` | Sem os placeholders |
| Suspeita | `susp_max`, `threat_family` | Ordinal e flag |
| Técnicas MITRE | `n_tecnicas`, `tec_*` (30 técnicas mais frequentes) | Aprendidas só no treino |
| Tempo e contexto | `hora`, `dia_semana`, `ordem_no_incidente`, `seg_desde_anterior`, `primeiro_alerta` | Só com alertas anteriores do incidente |

Ao todo são **87 numéricas e 3 categóricas**. Os detalhes estão em [Preparação](preparacao.md).

### Pré-processamento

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

## Técnica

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

## Avaliação do modelo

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

### Resultado da validação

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

## Interpretação do resultado

A seção 4.5 plota as **20 variáveis mais importantes** do Random Forest
(`feature_importances_`).
<span style="color:red">**Liste aqui as variáveis do topo do gráfico "Top 20 variáveis · Random Forest".**</span>

## Saídas

| Artefato | Onde fica |
|:---|:---|
| Tabela `comparacao` (F1 macro, recall TP, acurácia e tempo de cada modelo) | Memória do notebook (seção 4.3) |
| Gráfico "F1 macro na validação agrupada" | Saída da célula da seção 4.3 |
| `modelo_final` (Random Forest treinado) | Memória do notebook; **não é salvo** em disco nem registrado no MLflow |
