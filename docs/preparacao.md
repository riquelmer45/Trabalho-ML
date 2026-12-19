# Preparação dos dados

Esta página descreve **o que foi feito com os dados** entre a origem e o modelo, nos notebooks
`02_ajustes_dados_Ajustado` e `03_preparacao_Ajustado`. A preparação da primeira abordagem, por
alerta, está em [Abordagem por alerta](abordagem-por-alerta.md).

## Arquitetura

```mermaid
flowchart TD
    A["GUIDE_Train.csv / GUIDE_Test.csv<br/>somente leitura"] -->|"notebook 02"| B
    B["guide_train_tratado / guide_test_tratado<br/>uma linha por evidência"] -->|"notebook 03: agregação"| C
    C["incidentes.parquet<br/>uma linha por incidente, em unidades de negócio"] -->|"notebook 03: escala e codificação"| D
    D["incidentes_preparado.parquet<br/>176 atributos entre 0 e 1"]
```

Os dados brutos são **somente leitura**. Tudo o que é gerado vai para a pasta de saída:
`data/processed/` no computador local ou `/Volumes/mltrabalho/processed/databaseprocessed` no
Databricks.

## Ajustes (notebook 02)

Treino e teste recebem **as mesmas regras**:

| Verificação | Resultado | Decisão |
|:---|:---|:---|
| Estrutura | 45 colunas em comum; o teste tem ainda `Usage` | Mesmo esquema para os dois |
| Espaços extras | Nenhum nas oito colunas categóricas verificadas | Nada a corrigir |
| Chave do incidente | `OrgId` + `IncidentId` (igual a `Id`): 730.778 incidentes, nenhum com rótulo conflitante | É a chave do projeto |
| Código reservado | 24 colunas usam o maior código para "não informado" | Vira nulo |
| Textos `DomainPII_...` | Resíduo da anonimização em `AntispamDirection` e `LastVerdict` | Vira nulo |
| Linhas idênticas | 22.559 repetições no treino e 104 no teste | Agrupadas; a frequência fica em `n_registros` |
| Nulos | Ausência estrutural | Não são imputados |

### Alertas em comum entre treino e teste

Não há linha nem incidente repetido entre os dois arquivos, mas **257.060 alertas aparecem em
ambos**, em incidentes diferentes, e quase sempre com o mesmo rótulo (100%, arredondado). Com eles
no treino, o modelo poderia reconhecer o alerta em vez de aprender o padrão.

**Regra:** o teste não muda. Os **103.881** incidentes de treino que compartilham algum alerta com
o teste são marcados no notebook 02 (`alerta_no_teste`) e retirados no 03.

## O que entra no treino e no teste

| Grupo do treino original | Incidentes | Evidências | Destino |
|:---|--:|--:|:---|
| Com rótulo e sem alerta no teste | 603.304 | 4.822.334 | **fica no treino** |
| Com rótulo e com alerta no teste | 103.804 | 4.643.163 | sai |
| Sem rótulo | 23.593 | 51.225 | sai |
| Sem rótulo e com alerta no teste | 77 | 115 | sai |

O teste mantém os **303.220 incidentes** (4.147.992 evidências).

!!! warning "O custo de evitar o vazamento"
    Os incidentes retirados por compartilhar alertas são os maiores: 44,73 evidências por
    incidente, contra 7,99 nos que ficam. O treino tem, então, menos incidentes grandes do que o
    teste.

## Uma linha por incidente

| Grupo | Colunas |
|:---|:---|
| Volume | `n_evidencias`, `n_alertas`, `n_detectores`, `n_titulos` |
| Composição | `evid_<entidade>`, `alertas_<categoria>`, `evid_impactadas` |
| Entidades distintas | `n_contas`, `n_ips`, `n_dispositivos`, `n_arquivos`, `n_urls`, `n_mensagens`, `n_paises` |
| Veredito, malware e e-mail | `veredito_<valor>`, `evid_com_malware`, `email_<direção>` |
| Técnicas MITRE | `n_tecnicas` e a presença de cada uma das 25 técnicas escolhidas no treino |
| Diversidade e ritmo | `entropia_entidades`, `duracao_s`, `intervalo_medio_alertas_s` |
| Suspeita | `nivel_suspeita` (ausente < Suspicious < Incriminated) |
| Contexto | categoria, detector e título do primeiro alerta, `familia_so` |
| Tempo | `hora`, como seno e cosseno; `dia_semana` fica só para consulta |

- **`ActionGrouped` e `ActionGranular` ficam fora:** são ações de resposta, posteriores à triagem.
- **Identificadores anônimos nunca entram como número:** viram contagem de valores distintos.
- **`OrgId` fica fora dos atributos**, para o modelo não decorar a empresa.

O resultado, `incidentes.parquet`, tem **906.524 incidentes e 104 colunas**.

| Classe | Treino | % | Teste | % |
|:---|--:|--:|--:|--:|
| `FalsePositive` | 188.950 | 31,3 | 92.465 | 30,5 |
| `BenignPositive` | 299.142 | 49,6 | 148.215 | 48,9 |
| `TruePositive` | 115.212 | 19,1 | 62.540 | 20,6 |

## Blocos de tempo para a validação

O treino é dividido em cinco blocos de dias seguidos (`grupo_validacao`), para validar sempre no
futuro:

| Bloco | Início | Fim | Incidentes | % `TruePositive` |
|:-:|:---|:---|--:|--:|
| 1 | 20/11/2023 | 04/06/2024 | 114.028 | 19,9 |
| 2 | 05/06/2024 | 07/06/2024 | 145.076 | 19,5 |
| 3 | 08/06/2024 | 10/06/2024 | 96.109 | 22,3 |
| 4 | 11/06/2024 | 12/06/2024 | 106.394 | 17,9 |
| 5 | 13/06/2024 | 17/06/2024 | 141.697 | 16,8 |

O primeiro bloco é longo porque 98,3% dos incidentes começam em junho de 2024.

## Escalonamento e codificação

Os parâmetros são aprendidos **só no treino**; o teste apenas recebe a transformação.

| Grupo | Passos | Motivo |
|:---|:---|:---|
| Discretas e contínuas de cauda longa | `log1p` → `MinMaxScaler` | A maioria dos incidentes é pequena e alguns têm milhares de evidências |
| Entropia e hora (seno e cosseno) | `MinMaxScaler` | Já variam em uma faixa curta |
| Ordinal | `OrdinalEncoder` → `MinMaxScaler` | Preserva a ordem |
| Nominais | `OneHotEncoder` com até 30 categorias | Detector e título têm milhares de códigos |

São **95 colunas de entrada**, que viram **176 atributos**. No teste, 214 incidentes têm algum
atributo acima do máximo do treino. Eles não são cortados: o tamanho fora do comum é informação.

## Conferências

- A soma de `n_registros` e a de `n_evidencias` reproduzem o total de evidências de cada conjunto.
- Cada incidente aparece uma única vez, em um único conjunto.
- As contagens por entidade somam `n_evidencias`, e as por categoria somam `n_alertas`.
- Todo incidente tem rótulo, e não há célula vazia.
- Sem os incidentes marcados, nenhum alerta do treino existe no teste.

## Saídas

| Arquivo (pasta de saída) | Conteúdo |
|:---|:---|
| `guide_train_tratado/`, `guide_test_tratado/` | Evidências tratadas, em Parquet |
| `incidentes.parquet` | Um incidente por linha, em unidades de negócio |
| `dicionario_incidentes.csv` | Descrição, tipo e papel de cada coluna |
| `incidentes_preparado.parquet` | Chaves, bloco de validação, atributos escalonados e alvo |
| `preprocessador_incidentes.joblib` | Transformações ajustadas no treino |
| `preparacao_listas.json` | Entidades, categorias e técnicas escolhidas no treino |

## Limitações

- O teste oficial cobre o mesmo período do treino. Quem estima o comportamento no futuro é a
  validação por blocos.
- Há organizações presentes no treino e no teste: o resultado vale para empresas parecidas com as
  que o modelo já viu.
- 4.651 alertas aparecem em mais de um bloco (0,6% dos incidentes do treino), o que pode deixar a
  validação um pouco otimista.
