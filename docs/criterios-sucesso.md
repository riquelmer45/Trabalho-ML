# Critérios de sucesso

O sucesso do projeto é dado à completude dos objetivos de negócio definidos a seguir. Cada
objetivo está descrito no formato de história de usuário (**Como** / **Quero** / **Para** /
**Objetivo**), acompanhado dos respectivos critérios de aceite. A situação de cada critério
reflete o que foi executado no Databricks.

## Visão geral

| # | Objetivo de negócio | Solicitante (papel) | Entrega principal |
|:-:|:---|:---|:---|
| 1 | Conhecer a base e sua qualidade | Analista de SOC / cientista de dados | `00-dicionario-dados-ajustado` e `01-analise-exploratoria-ajustado` |
| 2 | Classificar o grau de cada alerta | Analista de SOC | `Tema05_GUIDE_Triagem`, seções 3 e 4 |
| 3 | Proteger os ataques reais (`TruePositive`) | Gestor do SOC | `Tema05_GUIDE_Triagem`, seção 4.4 |
| 4 | Descobrir perfis de alerta sem usar o rótulo | Gestor do SOC | `Tema05_GUIDE_Triagem`, seção 5 (planejada) |

---

## 1. Conhecer a base e sua qualidade

???+ success "Dicionário de dados e análise exploratória"
    **Como** cientista de dados do projeto<br>
    **Quero** descrever cada coluna e entender a qualidade e as relações da base<br>
    **Para** decidir o que entra no modelo e como tratar ausências e identificadores<br>
    **Objetivo** ter um diagnóstico documentado antes da modelagem

    **Critérios de aceite:**

    - [x] Descrever as 45 colunas (significado, tipo, cardinalidade e % de ausentes)
    - [x] Medir a distribuição do alvo e verificar em que nível (evidência, alerta, incidente) o rótulo é consistente
    - [x] Investigar os nulos: quanto falta, o que existe, onde aparece e se a ausência diz algo sobre o rótulo
    - [x] Fazer as análises univariada, bivariada, multivariada, de outliers e de correlação

    **Entrega:** `00-dicionario-dados-ajustado` (`dicionario.csv`, `escala.csv`),
    `01-analise-exploratoria-ajustado` (`eda/figuras`, `eda/tabelas`) e seções 1 e 2 do
    `Tema05_GUIDE_Triagem`.

## 2. Classificar o grau de cada alerta

???+ success "Modelo de classificação de `IncidentGrade`"
    **Como** analista de SOC<br>
    **Quero** que cada alerta receba uma previsão de `TruePositive`, `BenignPositive` ou `FalsePositive`<br>
    **Para** priorizar a fila de triagem<br>
    **Objetivo** um modelo claramente melhor que o palpite da classe mais comum

    **Critérios de aceite:**

    - [x] Comparar ao menos quatro algoritmos com a mesma validação (foram cinco, incluindo a referência)
    - [x] Validar sem vazamento entre incidentes (`GroupKFold` por organização + incidente)
    - [x] Superar a referência em F1 macro (0,796 contra 0,199)
    - [x] Avaliar uma única vez no teste oficial, sem incidentes em comum com o treino

    **Entrega:** `Tema05_GUIDE_Triagem`, seções 3 e 4, e as páginas
    [Preparação](preparacao.md), [Modelagem](modelagem.md) e [Avaliação](avaliacao.md).

## 3. Proteger os ataques reais

???+ success "Recall de `TruePositive`"
    **Como** gestor do SOC<br>
    **Quero** que o modelo deixe escapar o mínimo possível de ataques reais<br>
    **Para** não descartar uma ameaça como falso alarme<br>
    **Objetivo** alto recall para `TruePositive` e leitura explícita do erro TP → FP

    **Critérios de aceite:**

    - [x] Medir o recall de `TruePositive` na validação e no teste (0,831 no teste)
    - [x] Mostrar a matriz de confusão em contagem e em proporção por classe real
    - [ ] Registrar a conclusão sobre a célula "real `TruePositive` → previsto `FalsePositive`" (campo **Conclusão** do notebook ainda vazio)

    **Entrega:** `Tema05_GUIDE_Triagem`, seções 4.4 e 4.5.

## 4. Descobrir perfis de alerta

???+ success "Parte não supervisionada"
    **Como** gestor do SOC<br>
    **Quero** grupos de alertas com perfil parecido<br>
    **Para** associar uma ação de resposta a cada perfil<br>
    **Objetivo** perfis validados depois com o `IncidentGrade`

    **Critérios de aceite:**

    - [ ] Regras de associação (FP-Growth) em `MitreTechniques`, com suporte, confiança e lift
    - [ ] Agrupamento (K-Prototypes) dos alertas agregados, sem o rótulo
    - [ ] Validação a posteriori: distribuição de TP/BP/FP por grupo

    **Entrega:** seção 5 do `Tema05_GUIDE_Triagem`, por enquanto só planejada.

---

## Consolidado dos critérios de aceite

| Objetivo | Critérios de aceite | Concluídos | Observação |
|:---|:-:|:-:|:---|
| 1. Conhecer a base | 4 | 4 | — |
| 2. Classificar o alerta | 4 | 4 | — |
| 3. Proteger os TruePositive | 3 | 2 | Falta escrever a conclusão no notebook |
| 4. Perfis não supervisionados | 3 | 0 | Planejado, não executado |
| **Total** | **14** | **10** | |

## Pendências

| # | Pendência | Destrava |
|:-:|:---|:---|
| 1 | Preencher os campos **Conclusão:** do `Tema05_GUIDE_Triagem` | Texto final do relatório (objetivo 3) |
| 2 | Rodar a validação com `FRACAO_INCIDENTES = 1.0` (hoje 0,3) | Comparação final dos modelos na base inteira |
| 3 | Implementar a seção 5 (FP-Growth e K-Prototypes) | Objetivo 4 |

!!! info "Fonte"
    Objetivos extraídos do cabeçalho do notebook `Tema05_GUIDE_Triagem` ("classificar cada
    alerta como TruePositive, BenignPositive ou FalsePositive, protegendo principalmente os
    TruePositive") e da sua seção 5.
