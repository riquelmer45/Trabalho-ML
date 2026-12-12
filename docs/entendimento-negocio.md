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
| Databricks Free Edition | Workspace, notebooks e computação serverless |
| Unity Catalog | Catálogo `mltrabalho`, volume `raw.databaseraw` com os CSV e as saídas |

#### Recursos financeiros

Nenhum. Todas as ferramentas são gratuitas (Databricks Free Edition e bibliotecas de código
aberto). O principal limite é a memória da computação serverless, já que a base ocupa 3,4 GB
no pandas.

### Requisitos do projeto

#### Necessidades de negócio

- Reduzir o tempo de triagem, separando automaticamente o que é provável ataque.
- Não descartar ataques reais como alarme falso.
- Entender que características de um alerta indicam cada grau.

#### Requisitos funcionais

- Classificar cada alerta em `TruePositive`, `BenignPositive` ou `FalsePositive`.
- Medir o desempenho por classe, com destaque para o recall de `TruePositive`.
- Avaliar em dados nunca vistos (teste oficial), sem incidentes em comum com o treino.

#### Requisitos técnicos

|Ferramenta            | Descrição                            |
|:---------------------|:--------------------------------     |
|:simple-databricks: Databricks|Notebooks Python com computação serverless e dados no Unity Catalog.|
|:material-bookshelf: Bibliotecas|pandas, numpy, scikit-learn, LightGBM, SciPy, Matplotlib, Seaborn, prince e circlify.|
|:simple-materialformkdocs: MkDocs|Esta documentação, a partir do repositório-modelo da disciplina.|

#### Requisitos de dados

- `GUIDE_Train.csv` e `GUIDE_Test.csv` no volume `/Volumes/mltrabalho/raw/databaseraw/`.
- Rótulo `IncidentGrade` preenchido (99,46% das evidências do treino).
- Chaves da hierarquia evidência → alerta → incidente → organização (`Id`, `AlertId`,
  `IncidentId`, `OrgId`).

### Riscos

| Risco | Como foi tratado |
|:---|:---|
| **Vazamento de dados** | Remoção de `ActionGrouped` e `ActionGranular` (preenchidas depois da triagem), validação agrupada por incidente e teste usado uma única vez |
| **Rótulo inconsistente** | Verificação de em que nível o rótulo é estável; a unidade de análise passou a ser o alerta |
| **Memória** | Leitura com `low_memory=False`, remoção de `train_raw` depois da agregação (`del` + `gc.collect()`) |
| **Identificadores tratados como números** | Lista explícita de IDs codificados, sempre nominais |

### Análise custo-benefício

O custo é baixo (ferramentas gratuitas e horas da equipe). O benefício demonstrado é um modelo
que reconhece 83% dos ataques reais do teste, com 94% de precisão quando aponta um ataque. Em
um SOC, isso permitiria colocar no topo da fila os alertas mais prováveis de serem ameaças.

## Mineração de dados

**Meta técnica:** classificador multiclasse com **F1 macro** claramente superior ao de uma
referência que sempre prevê a classe mais comum, e **recall de `TruePositive`** alto.

**Plano executado:**

1. `00-dicionario-dados-ajustado`: descrever as 45 colunas.
2. `01-analise-exploratoria-ajustado`: análise exploratória completa.
3. `Tema05_GUIDE_Triagem`, seções 1 e 2: alvo, hierarquia do rótulo e investigação dos nulos.
4. `Tema05_GUIDE_Triagem`, seção 3: limpeza e agregação por alerta.
5. `Tema05_GUIDE_Triagem`, seção 4: cinco modelos, validação agrupada e avaliação no teste.
6. `Tema05_GUIDE_Triagem`, seção 5: parte não supervisionada (planejada).
