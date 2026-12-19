# Avaliação dos resultados

Enquanto a [Modelagem](modelagem.md) compara algoritmos, esta página olha para o **projeto**: o
resultado serve ao SOC? Os números vêm do notebook `05-avaliacao`.

## Resultado no teste oficial

LightGBM, 303.220 incidentes. O intervalo de 95% vem de 300 sorteios de **organizações** inteiras
(4.400 no teste), porque incidentes da mesma organização se parecem.

| Métrica | Teste | Intervalo de 95% |
|:---|--:|:-:|
| **F1 macro** | **0,692** | 0,648 a 0,722 |
| Acurácia balanceada | 0,708 | 0,663 a 0,738 |
| **Recall de `TruePositive`** | **0,729** | 0,665 a 0,787 |
| Precisão de `TruePositive` | 0,487 | 0,404 a 0,559 |

| Classe | Precisão | Recall | F1 | Incidentes |
|:---|--:|--:|--:|--:|
| `FalsePositive` | 0,801 | 0,698 | 0,746 | 92.465 |
| `BenignPositive` | 0,802 | 0,699 | 0,747 | 148.215 |
| `TruePositive` | 0,487 | 0,729 | 0,584 | 62.540 |

### Matriz de confusão

![Matriz de confusão do LightGBM no teste](imagens/resultados/matriz_confusao.png)

**Conclusão sobre o erro mais caro:** **5.235 ataques reais (8,4%)** são previstos como
`FalsePositive`. É o menor erro da linha dos ataques, mas não é desprezível: outros 11.726 (18,7%)
vão para `BenignPositive`. Por isso a classe prevista não decide sozinha o que o analista vê. Quem
decide é a política de alarme, abaixo.

O ponto fraco é a **precisão de `TruePositive`**: pouco mais da metade do que o modelo chama de
ataque não é. A maior confusão são 33.801 `BenignPositive` (22,8%) previstos como ataque, um erro
que custa tempo do analista, e não segurança.

## Política de alarme

Em vez de usar a classe mais provável, a política define um **corte de P(`TruePositive`)**: acima
dele, o incidente vai para a fila do analista; abaixo, para a fila de baixa prioridade. O corte,
**0,231**, é o maior que mantém 90% dos ataques na fila. Ele foi escolhido em previsões fora da
amostra do treino, sem olhar o teste.

| | Treino (fora da amostra) | Teste |
|:---|--:|--:|
| Recall de ataques | 0,900 | **0,919** |
| Incidentes fora da fila do analista | 50,0% | **47,8%** |
| Precisão na fila | 34,1% | 36,3% |
| Não ataques que saem da fila | 59,4% | 58,2% |

![Política de alarme](imagens/resultados/politica_alarme.png)

**Leitura:** o analista deixa de ver quase metade dos incidentes e ainda recebe 91,9% dos ataques.
Os 8,1% restantes ficam na fila de baixa prioridade.

### Quais ataques escapam

| Categoria do primeiro alerta | Ataques | Escapes | % que escapa |
|:---|--:|--:|--:|
| `InitialAccess` | 28.850 | 2.768 | 9,6 |
| `Exfiltration` | 2.261 | 714 | 31,6 |
| `Discovery` | 287 | 76 | 26,5 |
| `LateralMovement` | 89 | 49 | 55,1 |

`InitialAccess` concentra 54,8% dos escapes por ser a categoria com mais ataques. Nas outras três,
a **proporção** que escapa é alta. Mandar todas elas para o analista elevaria o recall só de 0,919
para 0,933, com 41.016 incidentes a mais na fila. O caminho é melhorar o modelo nessas etapas.

## Metas do projeto

As metas foram fixadas no início do notebook 05, antes dos resultados. São uma **proposta da
equipe**, ainda não validada com um SOC.

| # | Critério | Meta | Resultado | Atendido |
|:-:|:---|:-:|:-:|:-:|
| 1 | F1 macro no teste | ≥ 0,60 | 0,692 | sim |
| 2 | Recall de cada classe | ≥ 0,50 | 0,698 / 0,699 / 0,729 | sim |
| 3 | Recall de `TruePositive` com a política | ≥ 0,90 | 0,919 | sim, com pouca folga |
| 4 | Fila reduzida com a política | ≥ 30% | 47,8% | sim |
| 5 | Estabilidade: teste dentro da validação ± 2 desvios | 0,625 a 0,735 | 0,692 | sim |

## Confronto com os critérios de aceite

| Objetivo | Critério de aceite | Situação | Evidência |
|:-:|:---|:---|:---|
| 1 | Descrever as 45 colunas | atendido | Notebook 00, `dicionario.csv` |
| 1 | Distribuição do alvo e consistência do rótulo | atendido | Notebooks 00 a 02 |
| 1 | Investigação dos nulos | atendido | Notebooks 00 a 02 |
| 1 | Univariada, bivariada, multivariada, outliers e correlação | atendido | Notebook 01, `eda/` |
| 2 | Comparar ao menos quatro algoritmos | atendido | Notebook 04-1 (cinco, mais a referência) |
| 2 | Validação sem vazamento entre incidentes | atendido | Blocos de tempo; um incidente por linha |
| 2 | Superar a referência | atendido | F1 macro 0,692 contra 0,219 |
| 2 | Teste fora da escolha do modelo e do corte | atendido | Notebooks 04-1 e 05 |
| 3 | Medir o recall de `TruePositive` | atendido | 0,729; 0,919 com a política |
| 3 | Matriz de confusão em contagem e proporção | atendido | Notebook 04-1 |
| 3 | Conclusão sobre o erro TP → FP | atendido | 5.235 ataques (8,4%) |
| 4 | Regras de associação, agrupamento e validação a posteriori (3 critérios) | não atendido | Só planejados |

**Leitura consolidada:** 11 dos 14 critérios foram atendidos. Os 3 restantes são a parte não
supervisionada (ver [Implementação](implementacao.md)).

## Por que o resultado é menor que o da abordagem por alerta

A [abordagem por alerta](abordagem-por-alerta.md) chegou a F1 macro de 0,796. **Os números não são
comparáveis**, por dois motivos:

- **A unidade é outra:** lá se classifica o alerta; aqui, o incidente, que é o que o analista tria.
- **Há alertas repetidos:** cerca de 40% dos alertas do teste (257.060 de 637.320) também estão no
  treino, quase sempre com o mesmo rótulo. Aquele modelo os vê dos dois lados; este não.

## Revisão do processo

- **O que funcionou:**
    - Verificar nos dados qual é a chave do incidente.
    - Retirar do treino os incidentes com alertas do teste.
    - Validar pelo tempo e escrever a regra de desempate antes de ver o vencedor.
    - Escolher o corte da política fora da amostra.
- **O que pode melhorar:**
    - Quase toda a base está em duas semanas de junho de 2024; um período maior mostraria como o
      modelo envelhece.
    - Testar atributos de histórico por organização, calculados só com o passado.
    - Testar o modelo sem `nivel_suspeita` e `veredito_*`, que podem só chegar depois da triagem.

## Próximas etapas

!!! info "Decisão do notebook 05"
    **Implantar** como fila de priorização: as metas foram atendidas. No trabalho, a implantação é
    uma **simulação** (ver [Implementação](implementacao.md)).

| Ação | Responsável | Prazo |
|:---|:---|:---|
| Validar as metas com o SOC (no trabalho, com o professor) | Equipe | <span style="color:red">**data**</span> |
| Melhorar `LateralMovement`, `Exfiltration` e `Discovery` | Equipe | <span style="color:red">**data**</span> |
| Testar atributos por organização | Equipe | <span style="color:red">**data**</span> |
| Fazer a parte não supervisionada | Equipe | <span style="color:red">**data**</span> |
