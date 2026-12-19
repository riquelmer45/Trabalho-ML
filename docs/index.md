# Tema 05 · Triagem de incidentes no SOC (Microsoft GUIDE)

## Introdução

Centros de operações de segurança (SOC) recebem diariamente milhares de alertas gerados por
ferramentas de detecção. Cada incidente precisa ser triado por um analista, que decide se ele
é uma **ameaça real** (`TruePositive`), uma **atividade legítima que acionou o alerta**
(`BenignPositive`) ou um **alarme falso** (`FalsePositive`). Essa triagem manual é lenta, e
um ataque real descartado por engano é o erro mais caro.

Este trabalho usa a base pública **Microsoft GUIDE** para treinar modelos que classificam cada
incidente em uma dessas três classes, **protegendo principalmente os `TruePositive`**. Os notebooks
00 a 06 são feitos para rodar no computador local e no Databricks (ver
[Preparação do ambiente](preparacao-ambiente.md)) e seguem a metodologia
[CRISP-DM](metodologia.md).

## Dados do projeto

| Item | Valor |
|:---|:---|
| Base | Microsoft GUIDE (`GUIDE_Train.csv` e `GUIDE_Test.csv`) |
| Treino | 9.516.837 evidências, 1.265.644 alertas, 730.778 incidentes, 5.769 organizações |
| Colunas | 45 |
| Período do treino | 20/11/2023 a 17/06/2024 |
| Alvo | `IncidentGrade`: `TruePositive`, `BenignPositive`, `FalsePositive` |
| Unidade de análise | o **incidente** (evidências agregadas por `OrgId` + `IncidentId`) |

### Resultado principal

O **LightGBM** foi o modelo escolhido entre os cinco testados. No teste oficial (303.220
incidentes), alcançou **F1 macro de 0,692**, contra 0,219 da referência que sempre prevê a classe
mais comum. Com a **política de alarme**, 47,8% dos incidentes saem da fila do analista e **91,9% dos
ataques** continuam nela. Os detalhes estão em [Avaliação dos resultados](avaliacao.md).

Uma primeira modelagem, por alerta, está registrada em
[Abordagem por alerta](abordagem-por-alerta.md).

### Levantamento inicial

!!! info "Tipo do projeto"
    - [x] Análise exploratória
    - [x] Modelo preditivo
    - [x] Modelo de classificação
    - [ ] Modelo de agrupamento (planejado: K-Prototypes, ver [Implementação](implementacao.md))
    - [ ] Detecção de anomalias

### Nível de acesso

!!! warning "Confidencialidade"
    - [x] Público: a base GUIDE é pública e os identificadores já vêm codificados
    - [ ] Interno (toda a organização)
    - [ ] Restrito (apenas a área requisitante)

### Objetivos de negócio

!!! quote ""
    Classificar cada incidente como `TruePositive`, `BenignPositive` ou `FalsePositive`, para
    que o SOC priorize as ameaças reais e reduza o esforço com falsos alarmes, sem descartar
    ataques verdadeiros. Os objetivos detalhados estão em
    [Critérios de sucesso](criterios-sucesso.md).

## Sobre o projeto

### Histórico do documento

| Data       | Versão | Descrição                                                         | Autor |
| :--------- | :----- | :---------------------------------------------------------------- | :---- |
| 10/12/2026 | 0.1    | Estrutura inicial da documentação                                  | <span style="color:red">**Nome do autor**</span> |
| 11/12/2026 | 0.2    | Documentação refeita com base nos notebooks executados no Databricks | <span style="color:red">**Nome do autor**</span> |
| 19/12/2026 | 0.3    | Resultado por incidente (notebooks 00 a 06), correção da chave do incidente, política de alarme e implantação simulada | <span style="color:red">**Nome do autor**</span> |

### Dados do solicitante

``` mermaid
flowchart TD
    id1[Pós-graduação] --o id2[Disciplina de Machine Learning]
```

| Nome | Cargo / Função |
| :--- | :------------- |
| <span style="color:red">**Nome do professor**</span> | Professor(a) da disciplina |

### Dados da equipe técnica

| Nome | Responsabilidade |
| :--- | :--------------- |
| <span style="color:red">**Integrante 1**</span> | `Tema05_GUIDE_Triagem` e organização do workspace |
| <span style="color:red">**Integrante 2**</span> | `00-dicionario-dados-ajustado` e `01-analise-exploratoria-ajustado` |
| <span style="color:red">**Integrante 3**</span> | Documentação |
