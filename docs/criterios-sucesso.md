# Critérios de sucesso

O sucesso do projeto é dado à completude dos objetivos de negócio definidos a seguir. Cada
objetivo está descrito no formato de história de usuário (**Como** / **Quero** / **Para** /
**Objetivo**), acompanhado dos respectivos critérios de aceite. A situação de cada critério
reflete o que foi executado nos notebooks 00 a 06.

## Visão geral

| # | Objetivo de negócio | Solicitante (papel) | Entrega principal |
|:-:|:---|:---|:---|
| 1 | Conhecer a base e sua qualidade | Analista de SOC / cientista de dados | `00-dicionario-dados-ajustado` e `01-analise-exploratoria-ajustado` |
| 2 | Classificar o grau de cada incidente | Analista de SOC | Notebooks 02, 03 e 04-1 |
| 3 | Proteger os ataques reais (`TruePositive`) | Gestor do SOC | `05-avaliacao` e `06-implantacao` |
| 4 | Descobrir perfis de alerta sem usar o rótulo | Gestor do SOC | Planejada, não executada |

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
    `01-analise-exploratoria-ajustado` (`eda/figuras`, `eda/tabelas`) e
    `02_ajustes_dados_Ajustado`.

## 2. Classificar o grau de cada incidente

???+ success "Modelo de classificação de `IncidentGrade`"
    **Como** analista de SOC<br>
    **Quero** que cada incidente receba uma previsão de `TruePositive`, `BenignPositive` ou `FalsePositive`<br>
    **Para** priorizar a fila de triagem<br>
    **Objetivo** um modelo claramente melhor que o palpite da classe mais comum

    **Critérios de aceite:**

    - [x] Comparar ao menos quatro algoritmos com a mesma validação (foram cinco, mais a referência)
    - [x] Validar sem vazamento entre incidentes (uma linha por incidente e blocos de tempo)
    - [x] Superar a referência em F1 macro (0,692 contra 0,219)
    - [x] Escolher o modelo sem usar o teste oficial, que não tem incidentes nem alertas em comum com o treino

    **Entrega:** notebooks `02`, `03` e `04-1`, e as páginas
    [Preparação](preparacao.md), [Modelagem](modelagem.md) e [Avaliação](avaliacao.md).

## 3. Proteger os ataques reais

???+ success "Recall de `TruePositive`"
    **Como** gestor do SOC<br>
    **Quero** que o modelo deixe escapar o mínimo possível de ataques reais<br>
    **Para** não descartar uma ameaça como falso alarme<br>
    **Objetivo** alto recall para `TruePositive` e leitura explícita do erro TP → FP

    **Critérios de aceite:**

    - [x] Medir o recall de `TruePositive` no teste (0,729 com a classe prevista e 0,919 com a política de alarme)
    - [x] Mostrar a matriz de confusão em contagem e em proporção por classe real
    - [x] Registrar a conclusão sobre a célula "real `TruePositive` → previsto `FalsePositive`" (5.235 ataques, 8,4%)

    **Entrega:** notebooks `04-1`, `05` e `06`, e a página [Avaliação](avaliacao.md), que também
    confronta as cinco metas numéricas do projeto.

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
| 2. Classificar o incidente | 4 | 4 | — |
| 3. Proteger os TruePositive | 3 | 3 | — |
| 4. Perfis não supervisionados | 3 | 0 | Planejado, não executado |
| **Total** | **14** | **11** | |

## Pendências

| # | Pendência | Destrava |
|:-:|:---|:---|
| 1 | Executar a parte não supervisionada (FP-Growth e K-Prototypes) | Objetivo 4 |
| 2 | Validar as metas numéricas com o SOC (no trabalho, com o professor) | Aceite do objetivo 3 |

!!! info "Fonte"
    Objetivos extraídos do cabeçalho do `Tema05_GUIDE_Triagem` e da sua seção 5. A unidade passou do
    alerta para o incidente nos notebooks 02 a 06.
