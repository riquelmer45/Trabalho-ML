# Implementação

Um resultado só é útil quando quem decide consegue acessá-lo. O notebook `06-implantacao`
transforma o modelo em um **serviço** que recebe evidências brutas e devolve a fila do analista.

!!! note "É uma simulação"
    O serviço foi executado dentro do notebook, com incidentes do teste entregues em lotes. Não há
    um job agendado nem integração com um SOC real.

## Situação atual

| Item | Situação |
|:---|:---|
| Modelo final (LightGBM) | Salvo em `modelos/classificacao_incidentes.joblib` |
| Política de alarme (corte 0,231) | Salva em `modelos/politica_alarme.json` |
| Serviço `ClassificadorIncidentes` | Implementado e testado no notebook 06 |
| Entrada e saída em CSV (`classificar_csv`) | Testada com incidentes digitados |
| Painel dos resultados (Streamlit) | Pronto em `src/deployment/app.py` |
| Registro no MLflow e agendamento (Jobs) | Não feitos |

## O serviço

```mermaid
flowchart LR
    A["evidências brutas<br/>formato GUIDE"] --> B["limpeza<br/>(notebook 02)"]
    B --> C["agregação por incidente<br/>(notebook 03)"]
    C --> D["pré-processador<br/>(notebook 03)"]
    D --> E["LightGBM<br/>(notebook 04-1)"]
    E --> F["corte de P(TruePositive)<br/>(notebook 05)"]
    F --> G["fila do analista"]
    F --> H["fila de baixa prioridade"]
```

Cada lote precisa levar **todas** as evidências de cada incidente. Um incidente partido entre dois
lotes viraria dois incidentes incompletos.

## Testes feitos

**Produção igual ao treino.** Para 2.000 incidentes do teste, em 4 lotes, o serviço partiu do CSV
bruto e chegou às mesmas 99 colunas da base do notebook 03 e à mesma P(`TruePositive`), com
diferença zero.

| Resultado nos lotes simulados | Valor |
|:---|--:|
| Incidentes | 2.000 |
| Na fila do analista | 1.032 |
| Fora da fila | 48,4% |
| Recall de ataques | 92,5% |
| Precisão na fila | 39,3% |
| Ataques fora da fila | 33 |

**Incidentes digitados**, de uma organização que não está na base:

| Situação | Classe prevista | P(`TruePositive`) | Fila do analista |
|:---|:---|--:|:-:|
| Malware em máquina | `TruePositive` | 0,705 | sim |
| Phishing com link | `BenignPositive` | 0,346 | sim |
| Login de IP novo (rotina) | `BenignPositive` | 0,230 | não |

No phishing a classe prevista erra, mas a política mantém o incidente na fila. A rotina ficou
praticamente em cima do corte (0,231).

## Painel dos resultados

O painel em Streamlit (`src/deployment/app.py`) mostra as previsões dos 303.220 incidentes do teste:

| Aba | O que mostra |
|:---|:---|
| Resumo | Números principais, matriz de confusão e metas |
| Modelos | Comparação dos cinco algoritmos e atributos mais importantes |
| Política de alarme | Efeito do corte sobre os ataques achados e o tamanho da fila |
| Fila do analista | Incidentes do mais ao menos suspeito, e os ataques que escapam |
| Dia a dia | Recall de ataques e volume por dia |

Na barra lateral é possível mudar o corte e filtrar por categoria. Mudar o corte é uma **simulação**
sobre o teste: o corte do projeto (0,231) foi escolhido no treino. O passo a passo para abrir está em
[Preparação do ambiente](preparacao-ambiente.md).

O painel lê os arquivos de `src/deployment/dados/`. Se o modelo ou a política mudarem, rode
`src/deployment/gerar_dados.py`, que refaz as previsões e confere se batem com os notebooks.

## Monitoramento

| O que monitorar | Resultado na simulação | Sinal de alerta proposto |
|:---|:---|:---|
| Serviço | Tempo de 0,20 a 0,40 s por lote de 500; nenhuma categoria desconhecida e até 6 detectores nunca vistos por lote | Categorias ou detectores novos em volume |
| Dados (PSI, índice de estabilidade) | Abaixo de 0,01 em todas as variáveis | PSI acima de 0,25 |
| Resultado por dia | Recall de ataques de 0,765 a 0,967, média de **0,895** | Recall abaixo de 0,85 por dois dias seguidos |

![Recall de ataques e fila reduzida por dia](imagens/resultados/monitoramento_por_dia.png)

!!! warning "A meta vale no total, não em todos os dias"
    No conjunto do teste o recall é 0,919, mas a média diária (0,895) fica um pouco abaixo da meta
    de 0,90 e alguns dias ficam bem abaixo. Os 11 dias abaixo da meta, entre os 29 avaliados, são
    todos de maio de 2024 e têm poucos incidentes (de 320 a 532 cada). O PSI baixo também é esperado: o teste cobre o mesmo
    período do treino.

## Próximo passo: parte não supervisionada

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

Os notebooks já reconhecem o Databricks e ajustam os caminhos. O caminho natural seria:

| Entrega | Consumidor | Meio | Frequência |
|:---|:---|:---|:---|
| Modelo registrado | Equipe do projeto | MLflow (Unity Catalog) | A cada retreino |
| Fila de incidentes | Analista de SOC | Tabela em `mltrabalho.gold` | Diária (Job agendado) |

## Relatório final

| Artefato | Local |
|:---|:---|
| Documentação (este site) | Repositório, pasta `docs/`, e PDF em `reports/documentacao.pdf` |
| Notebooks 00 a 06 | Repositório, pasta `notebooks/` |
| `Tema05_GUIDE_Triagem` | Databricks, pasta `ML Trabalho` |
| Apresentação | <span style="color:red">**Informe o local da apresentação, se houver.**</span> |
