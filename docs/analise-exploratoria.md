# Análise exploratória

Esta página resume o desenho da análise exploratória: quais notebooks
existem, o que cada etapa responde e o que se concluiu. A EDA completa está no
`01-analise-exploratoria-ajustado`, que aplica o roteiro do template da disciplina à base GUIDE. O
`Tema05_GUIDE_Triagem` faz uma exploração focada na modelagem (seções 1 e 2).

## Mapa dos notebooks

| Notebook | Objetivo | Recorte | Saída principal |
|:---|:-:|:---|:---|
| `00-dicionario-dados-ajustado` | 1 | Treino completo, por coluna | `dicionario.csv`, `escala.csv` |
| `01-analise-exploratoria-ajustado` | 1 | Treino completo, por evidência | 608 figuras em `eda/figuras` e 620 tabelas em `eda/tabelas` |
| `Tema05_GUIDE_Triagem` (seções 1 e 2) | 1 e 2 | Treino completo | Distribuição do alvo, consistência do rótulo, investigação dos nulos e placeholders |

A coluna **Objetivo** referencia a numeração dos [critérios de sucesso](criterios-sucesso.md).

## Variáveis derivadas

A base não traz nenhuma variável numérica de verdade: há nominais, duas ordinais (`IncidentGrade` e
`SuspicionLevel`) e o instante. Para que a análise cubra todos os tipos, o `01-analise-exploratoria-ajustado` deriva, por
evidência:

| Variável | Tipo | O que mede |
|:---|:---|:---|
| `evidencias_por_alerta` | Discreta | Evidências do mesmo `AlertId` |
| `tipos_evidencia_por_alerta` | Discreta | Tipos de entidade distintos no alerta |
| `alertas_por_incidente` | Discreta | Alertas distintos no mesmo incidente (`OrgId` + `IncidentId`) |
| `intervalo_s` | Contínua | Segundos desde a evidência anterior do mesmo incidente |
| `duracao_incidente_s` | Contínua | Segundos entre a primeira e a última evidência do incidente |
| `entropia_por_alerta` | Contínua | Diversidade dos tipos de evidência no alerta (bits) |
| `hora_dia` | Temporal | Hora do dia (UTC) |
| `dia_semana` | Temporal | Dia da semana (0 = segunda-feira) |

A flag `ataque` marca as evidências `TruePositive`. Com as derivadas, a base analisada tem 42
nominais, 3 temporais, 3 discretas, 3 contínuas e 2 ordinais.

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
| Análises da equipe | Período crítico, títulos, técnicas MITRE, sistema operacional, antispam, origem, contas e IPs | Onde e quando os ataques se concentram? |
| Seleção de características | Papel de cada coluna: chave, entrada, derivar, alvo ou excluir | O que entra no modelo? |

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
- **Nominais como `category` no pandas.** Reduz a memória para 1.775 MB e acelera os
  agrupamentos.
- **Figura e tabela gravadas juntas.** A função `salvar` grava cada PNG em `eda/figuras` e a
  tabela que o originou em `eda/tabelas`, no padrão brasileiro (separador `;`, vírgula
  decimal). Assim o dado não diverge do gráfico.

## Insights

Os treze insights gerados no fim do `01-analise-exploratoria-ajustado` (`eda/tabelas/insights.csv`):

1. A proporção das classes depende da unidade. Por incidente, que é o que o modelo classifica: `BenignPositive` 49,0%, `FalsePositive` 30,4% e `TruePositive` 20,6%. Por evidência, `TruePositive` parecia 35,1%. Acurácia não serve; usar F1 macro e recall de TruePositive.
2. O rótulo é do incidente: 0 dos 730.778 incidentes têm rótulos conflitantes quando a chave é `OrgId` + `IncidentId`. A unidade de análise e do modelo é o incidente; já entre os alertas, 1.897 aparecem com mais de um rótulo, porque um alerta pode estar em vários incidentes.
3. Superdispersão de evidências por alerta (variância/média = 98): 2
4. A ausência é estrutural: `MitreTechniques` 57
5. Parte da ausência vem disfarçada: 24 colunas usam um código reservado no lugar do nulo. Tratado o código
6. 22.559 linhas idênticas a outra (0
7. As organizações são concentradas: as 3 maiores somam 13
8. O par de variáveis mais correlacionado (Spearman) é `alertas_por_incidente` x `duracao_incidente_s` (0,97): as derivadas de contagem caminham juntas; manter só uma delas se ficarem redundantes.
9. Na análise de correspondência
10. Na CA de `EntityType` x `IncidentGrade`, os 33 tipos de entidade se dividem entre 3 gravidades; o grupo mais populoso reúne 17 tipos.
11. Período crítico: 98
12. A técnica MITRE mais presente nos incidentes críticos é `T1078` (Valid Accounts)
13. O IP com mais disparos (código 0) soma 12.489 evidências em 94 organizações; 60,2% dos seus incidentes rotulados são críticos.

### Onde os ataques se concentram

As contagens são de **incidentes**; "crítico" é o incidente `TruePositive`. Países, contas e IPs são
códigos anônimos.

- **Período:** 98,3% dos incidentes começam em junho de 2024. O dia 05/06 tem o maior número de
  críticos (14.106).
- **E-mail:** 29,1% dos incidentes com mensagens recebidas (`Inbound`) são críticos, contra 22,0% dos
  que têm mensagens internas (`Intraorg`).
- **Contas:** as dez contas com mais incidentes críticos aparecem, cada uma, em uma só organização, e
  quase todos os seus incidentes são críticos.
- **IPs:** 36.088 dos 285.956 IPs aparecem em mais de uma organização. Volume não é ataque: os IPs de
  código 8 e 9 estão entre os dez com mais disparos e não têm nenhum incidente crítico.

## Seleção de características

O `01-analise-exploratoria-ajustado` termina com o papel de cada coluna (`eda/tabelas/selecao-caracteristicas.csv`):

| Papel | Colunas |
|:---|:---|
| **alvo** | `IncidentGrade` |
| **chave** | `Id`, `OrgId`, `IncidentId` |
| **entrada** | `DetectorId`, `AlertTitle`, `Category`, `OSFamily`, `SuspicionLevel`, `alertas_por_incidente`, `duracao_incidente_s`, `hora_dia` |
| **derivar** | `AlertId`, `Timestamp`, `MitreTechniques`, `EntityType`, `EvidenceRole`, `DeviceId`, `Sha256`, `IpAddress`, `Url`, `AccountUpn`, `NetworkMessageId`, `ThreatFamily`, `AntispamDirection`, `LastVerdict`, `CountryCode`, `evidencias_por_alerta`, `tipos_evidencia_por_alerta`, `intervalo_s`, `entropia_por_alerta` |
| **excluir** | `ActionGrouped`, `ActionGranular`, `AccountSid`, `AccountObjectId`, `AccountName`, `DeviceName`, `EmailClusterId`, `RegistryKey`, `RegistryValueName`, `RegistryValueData`, `ApplicationId`, `ApplicationName`, `OAuthApplicationId`, `FileName`, `FolderPath`, `ResourceIdName`, `ResourceType`, `Roles`, `OSVersion`, `State`, `City`, `dia_semana` |

As colunas "derivar" viram contagens, presenças ou intervalos por incidente no notebook 03. A
justificativa de cada coluna está no CSV.

## Reprodução

Execute `00-dicionario-dados-ajustado` e depois `01-analise-exploratoria-ajustado`. Com `MOSTRAR_FIGURAS = False`
(padrão), o notebook só grava as figuras no volume e mostra na tela apenas as principais.
