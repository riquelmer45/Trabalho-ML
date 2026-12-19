# Entendimento de negócio

## Marcos negociais

O andamento de cada fase está em [Status do projeto](status.md).

## Contexto

Um SOC (centro de operações de segurança) recebe mais alertas do que consegue investigar com
a mesma profundidade. Ferramentas como o Microsoft Defender XDR agrupam evidências em alertas
e alertas em incidentes, e um analista decide o grau de cada incidente:

| Grau | Significado | Custo de errar |
|:---|:---|:---|
| `TruePositive` | Ataque real | **Alto**: descartar um ataque real deixa a ameaça agir |
| `BenignPositive` | Atividade legítima que acionou a detecção (ex.: teste autorizado) | Médio: tempo de investigação |
| `FalsePositive` | A detecção errou | Baixo: tempo de investigação |

Por isso o objetivo não é só acertar mais: é **proteger principalmente os `TruePositive`**.

## Avaliar a situação

### Recursos

#### Equipe técnica

| Nome | Responsabilidade |
|:---|:---|
| <span style="color:red">**Integrante 1**</span> | `Tema05_GUIDE_Triagem` e organização do workspace |
| <span style="color:red">**Integrante 2**</span> | `00-dicionario-dados-ajustado` e `01-analise-exploratoria-ajustado` |
| <span style="color:red">**Integrante 3**</span> | Documentação |

#### Especialistas de negócio

Por se tratar de um trabalho acadêmico, o papel de especialista é exercido pelo professor da
disciplina, que define o tema (**Tema 05: triagem de incidentes no SOC**) e valida o
resultado. O conhecimento de domínio vem da documentação da base GUIDE.

| Nome | Função |
|:---|:---|
| <span style="color:red">**Nome do professor**</span> | Professor(a) da disciplina |

#### Infraestrutura

| Recurso | Uso |
|:---|:---|
| Computador local | Execução dos notebooks 00 a 06, com os dados em `data/` |
| Databricks Free Edition | Primeira versão dos notebooks e `Tema05_GUIDE_Triagem` |
| Unity Catalog | Catálogo `mltrabalho`, volume `raw.databaseraw` com os CSV e as saídas |

#### Recursos financeiros

Nenhum. Todas as ferramentas são gratuitas (Databricks Free Edition e bibliotecas de código
aberto). O principal limite é a memória da computação serverless, já que a base ocupa 3,4 GB
no pandas.

### Requisitos do projeto

#### Necessidades de negócio

- Reduzir o tempo de triagem, separando automaticamente o que é provável ataque.
- Não descartar ataques reais como alarme falso.
- Entender que características de um incidente indicam cada grau.

#### Requisitos funcionais

- Classificar cada incidente em `TruePositive`, `BenignPositive` ou `FalsePositive`.
- Medir o desempenho por classe, com destaque para o recall de `TruePositive`.
- Avaliar em dados nunca vistos (teste oficial), sem incidentes nem alertas em comum com o treino.
- Entregar uma fila priorizada, com um corte que mantenha pelo menos 90% dos ataques.

#### Requisitos técnicos

|Ferramenta            | Descrição                            |
|:---------------------|:--------------------------------     |
|:simple-databricks: Databricks|Notebooks Python com computação serverless e dados no Unity Catalog.|
|:material-bookshelf: Bibliotecas|PySpark, pandas, numpy, scikit-learn, LightGBM, XGBoost, SciPy, Matplotlib, Seaborn, prince e circlify.|
|:simple-materialformkdocs: MkDocs|Esta documentação, a partir do repositório-modelo da disciplina.|

#### Requisitos de dados

- `GUIDE_Train.csv` e `GUIDE_Test.csv` em `data/raw/` ou no volume
  `/Volumes/mltrabalho/raw/databaseraw/`.
- Rótulo `IncidentGrade` preenchido (99,46% das evidências do treino).
- Chaves da hierarquia evidência → alerta (`AlertId`) → incidente (`OrgId` + `IncidentId`) →
  organização (`OrgId`).

### Riscos

| Risco | Como foi tratado |
|:---|:---|
| **Vazamento de dados** | Remoção de `ActionGrouped` e `ActionGranular` (preenchidas depois da triagem), retirada dos incidentes de treino com alertas do teste, validação pelo tempo e teste fora das escolhas |
| **Rótulo inconsistente** | Conferência da chave: com `OrgId` + `IncidentId`, nenhum incidente tem rótulo conflitante |
| **Memória** | Ajustes e agregação em PySpark; tipos explícitos na leitura com pandas |
| **Identificadores tratados como números** | Lista explícita de IDs codificados, sempre nominais |

### Análise custo-benefício

O custo é baixo (ferramentas gratuitas e horas da equipe). No teste, a política de alarme tira
**47,8% dos incidentes** da fila do analista e mantém nela **91,9% dos ataques**. O custo são os
8,1% de ataques que vão para a fila de baixa prioridade.

## Mineração de dados

**Meta técnica:** classificador multiclasse com **F1 macro** claramente superior ao de uma
referência que sempre prevê a classe mais comum, e **recall de `TruePositive`** alto.

**Plano executado:**

1. `00-dicionario-dados-ajustado`: descrever as 45 colunas e conferir a chave do incidente.
2. `01-analise-exploratoria-ajustado`: análise exploratória completa.
3. `02_ajustes_dados_Ajustado`: tratar treino e teste e marcar os alertas em comum.
4. `03_preparacao_Ajustado`: uma linha por incidente, blocos de tempo e escalonamento.
5. `04-1-modelagem-classificacao`: cinco modelos, validação pelo tempo e teste.
6. `05-avaliacao`: incerteza, política de alarme e confronto com as metas.
7. `06-implantacao`: serviço, fila do analista e monitoramento, em simulação.

Além deles, o `Tema05_GUIDE_Triagem` testou a classificação por alerta (ver
[Abordagem por alerta](abordagem-por-alerta.md)). A parte não supervisionada segue planejada.
