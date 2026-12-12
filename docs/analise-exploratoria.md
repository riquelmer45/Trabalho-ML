# Análise exploratória

Esta página resume o desenho da análise exploratória feita no Databricks: quais notebooks
existem, o que cada etapa responde e o que se concluiu. A EDA completa está no
`01-analise-exploratoria-ajustado`, que aplica o roteiro do template da disciplina à base GUIDE. O
`Tema05_GUIDE_Triagem` faz uma exploração focada na modelagem (seções 1 e 2).

## Mapa dos notebooks

| Notebook | Objetivo | Recorte | Saída principal |
|:---|:-:|:---|:---|
| `00-dicionario-dados-ajustado` | 1 | Treino completo, por coluna | `dicionario.csv`, `escala.csv` |
| `01-analise-exploratoria-ajustado` | 1 | Treino completo, por evidência | Mais de 200 figuras em `eda/figuras` e as tabelas em `eda/tabelas` |
| `Tema05_GUIDE_Triagem` (seções 1 e 2) | 1 e 2 | Treino completo | Distribuição do alvo, consistência do rótulo, investigação dos nulos e placeholders |

A coluna **Objetivo** referencia a numeração dos [critérios de sucesso](criterios-sucesso.md).

## Variáveis derivadas

A base não traz nenhuma variável numérica de verdade: tudo é nominal, o alvo é ordinal e há o
instante. Para que a análise cubra todos os tipos, o `01-analise-exploratoria-ajustado` deriva, por
evidência:

| Variável | Tipo | O que mede |
|:---|:---|:---|
| `evidencias_por_alerta` | Discreta | Evidências do mesmo `AlertId` |
| `tipos_evidencia_por_alerta` | Discreta | Tipos de entidade distintos no alerta |
| `alertas_por_incidente` | Discreta | Alertas distintos no mesmo `IncidentId` |
| `intervalo_s` | Contínua | Segundos desde a evidência anterior do mesmo incidente |
| `entropia_por_alerta` | Contínua | Diversidade dos tipos de evidência no alerta (bits) |
| `hora_dia` | Temporal | Hora do dia (UTC) |
| `dia_semana` | Temporal | Dia da semana (0 = segunda-feira) |

A flag `ataque` marca as evidências `TruePositive`. Com as derivadas, a base analisada tem 43
nominais, 3 temporais, 3 discretas, 2 contínuas e 1 ordinal.

## Desenho da EDA

| Seção | Técnica | O que responde |
|:---|:---|:---|
| Análises iniciais | Contagens, memória, `describe`, 10 maiores organizações | Qual o tamanho e a concentração da base? |
| Univariada nominal | Top 10 categorias de cada coluna, com a média por categoria | Como cada categoria se distribui? |
| Univariada contínua e discreta | Mínimo e máximo, dispersão, caixa, caixa dos quartis e histograma (escala log), mais localização, dispersão, assimetria e curtose | Qual a forma de cada distribuição? |
| Superdispersão | Evidências por alerta contra uma Poisson de mesma média | As contagens seguem um processo aleatório simples? |
| Temporal | Linha do tempo diária, por hora e por dia da semana, e % de TP por mês | O volume e a gravidade mudam no tempo? |
| Ordinal | Frequência por nível de `IncidentGrade`, mediana e moda | Como a gravidade se distribui? |
| Bivariada | Média das numéricas por categoria, nominais no tempo, contingência nominal × `IncidentGrade`, numéricas por nível de gravidade | O que anda junto com a gravidade? |
| Multivariada | Análise de correspondência (prince) entre pares de colunas com até 35 categorias, com grupos desenhados em círculos (circlify) | Que categorias se associam? |
| Valores ausentes | Preenchidos por coluna e por `EntityType` | A ausência é aleatória ou estrutural? |
| Outliers | Limites pelo IQR (1,5 × intervalo interquartil) e linhas idênticas | Há valores atípicos ou duplicados? |
| Correlação | Spearman entre numéricas e ordinais | Que variáveis são redundantes? |
| Seleção de características | Papel de cada coluna: entrada, derivar, divisão, alvo, avaliar ou excluir | O que entra no modelo? |

![](imagens/eda-steps.png)

### Escolhas metodológicas

- **Spearman em vez de Pearson.** As variáveis são assimétricas, com cauda longa, e as
  ordinais só têm ordem.
- **Escala logarítmica nos histogramas e linhas do tempo.** Picos de milhares de evidências
  escondem o resto da distribuição.
- **Contagem por alerta, além de por evidência.** Por evidência, um alerta com mil evidências
  pesa mil vezes. A comparação com a Poisson é feita por alerta.
- **Análise de correspondência só com baixa cardinalidade.** IDs com milhares de categorias
  ficam de fora; só vira figura o par cujas duas dimensões explicam pelo menos 80% da inércia.
- **Nominais como `category` no pandas.** Reduz a memória para 1.753 MB e acelera os
  agrupamentos.
- **Figura e tabela gravadas juntas.** A função `salvar` grava cada PNG em `eda/figuras` e a
  tabela que o originou em `eda/tabelas`, no padrão brasileiro (separador `;`, vírgula
  decimal). Assim o dado não diverge do gráfico.

## Insights

Os dez insights gerados no fim do `01-analise-exploratoria-ajustado` (gravados em
`eda/tabelas/insights.csv`, conforme a última execução, em 11/12/2026):

1. **Três classes desbalanceadas:** `TruePositive` 35,1%, `BenignPositive` 43,4% e
   `FalsePositive` 21,5% das evidências rotuladas (0,5% sem rótulo). A acurácia não serve, e o
   projeto usa F1 macro protegendo sobretudo os `TruePositive`.
2. **O rótulo é consistente no alerta, não no incidente:** 99,85% dos alertas têm um único
   `IncidentGrade`, enquanto 20,8% dos incidentes misturam rótulos diferentes. A unidade de
   análise é o alerta, e a validação agrupa por incidente (ou `OrgId`), sem embaralhar
   evidências.
3. **Superdispersão de evidências por alerta:** a razão variância/média é 98 (média 7,52,
   variância 734,9). 2,4% dos alertas têm uma única evidência, contra 0,4% previstos por uma
   Poisson.
4. **Ausência estrutural:** `MitreTechniques` tem 57,5% de ausentes e `ActionGrouped` e
   `ActionGranular` têm 99,4%. A ação só existe para incidentes contidos e a técnica só quando
   mapeada. A ausência deve ser codificada, não imputada.
5. **O tipo da entidade explica a ausência:** colunas de registro, e-mail e arquivo só se
   aplicam ao `EntityType` correspondente. 99,2% das evidências não têm `ThreatFamily` porque
   não envolvem malware.
6. **Rajadas:** 22.559 linhas são idênticas a outra (0,24% da base) e 86,8% dos intervalos
   entre evidências do mesmo incidente são zero. Agregar por alerta preserva o volume sem
   repetir linhas.
7. **Organizações concentradas:** as 3 maiores somam 13,6% das evidências (8,9% só na maior).
   Separar treino e validação por `OrgId` evita vazar o perfil de um locatário.
8. **Correlação:** o par mais correlacionado é `tipos_evidencia_por_alerta` ×
   `entropia_por_alerta` (Spearman 0,89). Se forem redundantes, basta manter uma das duas.
9. **Análise de correspondência:** 27 dos 30 pares de baixa cardinalidade passam de 80% de
   inércia em duas dimensões. Fora os triviais, o mais forte é `OSFamily` × `LastVerdict`.
10. **`EntityType` × `IncidentGrade`:** os 33 tipos de entidade se dividem entre as 3
    gravidades, e o grupo mais populoso reúne 17 tipos.

## Seleção de características

O `01-analise-exploratoria-ajustado` termina com o papel de cada coluna (`eda/tabelas/selecao-caracteristicas.csv`):

| Papel | Colunas |
|:---|:---|
| **alvo** | `IncidentGrade` |
| **excluir** | `Id`, `DeviceName` (redundante com `DeviceId`), `ApplicationName` (redundante com `ApplicationId`) |
| **avaliar** | `ActionGrouped`, `ActionGranular` (risco de vazamento), `AccountObjectId` (redundante) |
| **divisão** | `OrgId`, para a validação cruzada por grupo |
| **derivar** | `IncidentId`, `AlertId`, `Timestamp`, que geram contagens, intervalos, hora e dia |
| **entrada** | as demais colunas e as sete derivadas |

## Reprodução

Execute `00-dicionario-dados-ajustado` e depois `01-analise-exploratoria-ajustado`. Com `MOSTRAR_FIGURAS = False`
(padrão), o notebook só grava as figuras no volume e mostra na tela apenas as principais.
