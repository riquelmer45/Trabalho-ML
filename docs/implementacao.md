# Implementação

Um resultado só é útil quando quem decide consegue acessá-lo. Nesta fase do trabalho, **nada
foi implantado**: o modelo existe apenas na memória do notebook `Tema05_GUIDE_Triagem`, e o
notebook `06-implantacao` do template não foi adaptado. Esta página registra o que existe hoje
e o que foi planejado.

## Situação atual

| Item | Situação |
|:---|:---|
| Modelo final (Random Forest) | Treinado e avaliado no notebook; **não salvo** em disco nem registrado no MLflow |
| Previsões | Não gravadas |
| Agendamento (Jobs) | Não configurado |
| Tabelas `bronze`, `silver` e `gold` | Schemas criados, sem tabelas |

## Próximos passos: parte não supervisionada

Planejado na seção 5 do `Tema05_GUIDE_Triagem`. O rótulo fica fora da modelagem e volta só
para validar.

```mermaid
flowchart LR
    A["alertas agregados<br/>sem o rótulo"] --> B["FP-Growth<br/>MitreTechniques"]
    A --> C["K-Prototypes<br/>numéricas + categóricas"]
    B --> D["regras com suporte,<br/>confiança e lift"]
    C --> E["grupos de alertas"]
    D --> F["cruzar com IncidentGrade"]
    E --> F
    F --> G["perfil com ação<br/>de resposta para o SOC"]
```

1. **FP-Growth em `MitreTechniques`:** cada alerta com técnica é uma cesta. No Databricks, usar
   `pyspark.ml.fpm.FPGrowth`, que roda na base inteira. Reportar suporte, confiança e lift e
   cruzar as regras mais fortes com o `IncidentGrade`.
2. **K-Prototypes nos alertas agregados:** amostra estratificada e sem o rótulo, com dados
   mistos (numéricos e categóricos). Escolher o número de grupos pelo custo e pela
   interpretabilidade.
3. **Validação a posteriori:** distribuição de TP/BP/FP por grupo. Um grupo com classe
   dominante vira um perfil com ação de resposta para o SOC.

## Plano de implantação (proposta)

Caso o modelo seja levado adiante, o caminho natural dentro do próprio Databricks seria:

| Entrega | Consumidor | Meio | Frequência |
|:---|:---|:---|:---|
| Modelo registrado | Equipe do projeto | MLflow (Unity Catalog) | A cada retreino |
| Previsões por alerta | Analista de SOC | Tabela em `mltrabalho.gold` | Diária (Job agendado) |

## Monitoramento e manutenção (proposta)

| O que monitorar | Como | Ação se desviar |
|:---|:---|:---|
| F1 macro e recall de `TruePositive` | Comparar as previsões com o rótulo dado pelo analista | Retreinar |
| Distribuição das classes previstas | Proporção de TP/BP/FP por dia | Investigar mudança de origem |
| Novas categorias | Fração de `AlertTitle` e `DetectorId` que caem em "Outros" | Retreinar o `TopNCodificador` |

## Relatório final

| Artefato | Local |
|:---|:---|
| Documentação (este site) | Repositório da disciplina, pasta `docs/` |
| Notebooks | Databricks, pasta `ML Trabalho` |
| Apresentação | <span style="color:red">**Informe o local da apresentação, se houver.**</span> |
