# Modelagem dos dados

Esta página descreve o experimento do notebook `04-1-modelagem-classificacao`. O experimento
anterior, por alerta, está em [Abordagem por alerta](abordagem-por-alerta.md).

## Problema

Classificar cada **incidente** como `TruePositive`, `BenignPositive` ou `FalsePositive`,
protegendo principalmente os `TruePositive`. Isso corresponde aos objetivos 2 e 3 dos
[critérios de sucesso](criterios-sucesso.md).

## Dados

Uma linha por incidente (`OrgId` + `IncidentId`), com 176 atributos (ver
[Preparação](preparacao.md)): **603.304 incidentes** no treino e **303.220** no teste.

## Métricas

| Métrica | Leitura |
|:---|:---|
| **F1 macro** | Média do F1 das três classes, com o mesmo peso. É o critério de escolha. |
| **Recall de `TruePositive`** | Fração dos ataques reais que o modelo reconhece. |
| Acurácia balanceada | Média do recall das três classes. |
| Acurácia | Só para comparação: engana com classes desiguais. |

A referência responde sempre `BenignPositive`. No teste ela tem acurácia de 0,489 sem reconhecer
nenhum ataque, mas F1 macro de apenas **0,219**.

## Validação pelo tempo

A validação usa **janela crescente**: treina nos blocos anteriores e valida no seguinte.

| Rodada | Treina com os blocos | Valida no bloco |
|:-:|:-:|:-:|
| 1 | 1 | 2 |
| 2 | 1 e 2 | 3 |
| 3 | 1 a 3 | 4 |
| 4 | 1 a 4 | 5 |

A mesma árvore de decisão foi avaliada das duas formas: a divisão aleatória dá F1 macro de 0,688,
e a divisão pelo tempo, 0,662 ± 0,027. A aleatória promete 0,026 a mais e esconde a variação entre
os períodos.

![Divisão aleatória comparada com a divisão pelo tempo](imagens/resultados/divisao_aleatoria_x_tempo.png)

## Modelos testados

A `GridSearchCV` testa a grade de cada modelo nas quatro rodadas. Todos, menos o Naive Bayes,
compensam o desbalanceamento com pesos por classe.

| Modelo | Melhor configuração | F1 macro (média ± desvio) | Pior bloco | Melhor bloco | Treino (s) |
|:---|:---|:-:|:-:|:-:|--:|
| XGBoost | `max_depth=10` | 0,680 ± 0,025 | 0,657 | 0,715 | 14,0 |
| **LightGBM** | `num_leaves=127` | **0,680 ± 0,027** | 0,659 | 0,718 | **6,9** |
| Random Forest | `min_samples_leaf=1` | 0,680 ± 0,031 | 0,657 | 0,722 | 18,3 |
| Regressão Logística | `C=1.0` | 0,638 ± 0,025 | 0,621 | 0,675 | 51,2 |
| Naive Bayes categórico | `n_bins=10`, `alpha=1.0` | 0,549 ± 0,031 | 0,527 | 0,595 | 2,0 |

![Comparação dos modelos](imagens/resultados/comparacao_modelos.png)

**Escolha:** XGBoost, LightGBM e Random Forest empatam (diferença menor que 0,001). A regra de
desempate, para diferenças de até 0,005, é o menor tempo de treino. Vence o **LightGBM**.

## Resultado técnico no teste

O vencedor foi retreinado com o treino inteiro e aplicado aos 303.220 incidentes do teste:

| Métrica | LightGBM | Referência |
|:---|--:|--:|
| **F1 macro** | **0,692** | 0,219 |
| **Recall de `TruePositive`** | **0,729** | 0 |
| Acurácia balanceada | 0,708 | 0,333 |
| Acurácia | 0,705 | 0,489 |

O F1 macro do teste fica dentro da faixa vista na validação (0,659 a 0,718). A leitura por classe
e a matriz de confusão estão em [Avaliação dos resultados](avaliacao.md).

## A pergunta binária: é ataque ou não?

A probabilidade P(`TruePositive`) ordena a fila do analista. A **precisão média (AP)** dessa
ordenação é **0,657**, contra 0,206 de uma fila ao acaso.

![Curva de precisão e recall para ataques](imagens/resultados/curva_pr_ataque.png)

## Interpretação

A importância por permutação mede quanto o F1 macro cai quando um atributo é embaralhado
(amostra de 30.000 incidentes do teste):

| Atributo | Queda no F1 macro |
|:---|--:|
| `evid_CloudLogonSession` | 0,1396 |
| `evid_CloudLogonRequest` | 0,0361 |
| `alertas_CommandAndControl` | 0,0326 |
| `n_contas` | 0,0252 |
| `entropia_entidades` | 0,0244 |
| `alertas_InitialAccess` | 0,0225 |

![Importância dos atributos por permutação](imagens/resultados/importancia_permutacao.png)

!!! warning "Dependência de um atributo"
    As evidências de sessão de login na nuvem pesam quase quatro vezes mais que o segundo
    atributo. Se essa fonte mudar, o modelo perde a sua principal pista.

## Saídas

| Artefato (pasta de saída) | Conteúdo |
|:---|:---|
| `modelos/classificacao_incidentes.joblib` | Modelo, lista de atributos e classes |
| `modelos/metricas_classificacao.json` | Métricas de validação e de teste |
| `modelagem/figuras/` | Figuras do notebook |
