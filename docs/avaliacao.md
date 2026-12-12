# Avaliação dos resultados

Enquanto a avaliação feita em [Modelagem dos dados](modelagem.md) é **técnica**, esta página
olha para o **projeto como um todo**: os resultados atendem aos objetivos, o processo foi
conduzido corretamente, e o que fazer em seguida.

## Resultado no teste oficial

Seção 4.4 do `Tema05_GUIDE_Triagem`. O **Random Forest** foi treinado nos 1.248.789 alertas
de treino e avaliado **uma única vez** nos 637.320 alertas de `GUIDE_Test.csv`.

| Métrica | Valor |
|:---|--:|
| **F1 macro** | **0,796** |
| **Recall `TruePositive`** | **0,831** |
| Acurácia | 0,817 |

| Classe | Precisão | Recall | F1 | Alertas no teste |
|:---|--:|--:|--:|--:|
| `FalsePositive` | 0,706 | 0,722 | 0,714 | 120.641 |
| `BenignPositive` | 0,740 | 0,851 | 0,792 | 218.759 |
| `TruePositive` | 0,943 | 0,831 | 0,884 | 297.920 |
| Média macro | 0,796 | 0,801 | 0,796 | 637.320 |
| Média ponderada | 0,829 | 0,817 | 0,820 | 637.320 |

**Leitura:**

- O F1 macro do teste (0,796) ficou próximo ao da validação (0,783). O modelo generaliza para
  incidentes que não viu.
- **`TruePositive` é a classe mais bem resolvida:** quando o modelo diz que é ataque, acerta
  94,3% das vezes, e reconhece 83,1% dos ataques reais. Cerca de 16,9% dos ataques reais
  (aproximadamente 50 mil alertas) são previstos como `BenignPositive` ou `FalsePositive`.
- **`FalsePositive` é a classe mais difícil** (F1 0,714), confundida principalmente com
  `BenignPositive`. As duas são "não ataque", e esse erro custa menos ao SOC.

!!! warning "A célula mais importante da matriz de confusão"
    O notebook destaca a célula **real `TruePositive` → previsto `FalsePositive`**: ataques
    reais descartados como alarme falso.
    <span style="color:red">**Copie da matriz de confusão (seção 4.4) a contagem e a proporção dessa célula.**</span>

## Confronto com os critérios de aceite

| Objetivo | Critério de aceite | Situação | Evidência |
|:-:|:---|:---|:---|
| 1 | Descrever as 45 colunas | atendido | `00-dicionario-dados-ajustado`, `dicionario.csv` |
| 1 | Distribuição do alvo e consistência do rótulo | atendido | `Tema05_GUIDE_Triagem` 1.3 e 1.5 |
| 1 | Investigação dos nulos | atendido | `Tema05_GUIDE_Triagem` seção 2 |
| 1 | Univariada, bivariada, multivariada, outliers e correlação | atendido | `01-analise-exploratoria-ajustado`, `eda/` |
| 2 | Comparar ao menos quatro algoritmos | atendido | `Tema05_GUIDE_Triagem` 4.3 (5 modelos) |
| 2 | Validação sem vazamento entre incidentes | atendido | `GroupKFold` por `grupo`; 0 incidentes em comum no teste |
| 2 | Superar a referência | atendido | F1 macro 0,796 contra 0,199 |
| 2 | Avaliar uma única vez no teste | atendido | `Tema05_GUIDE_Triagem` 4.4 |
| 3 | Medir o recall de `TruePositive` | atendido | 0,831 no teste |
| 3 | Matriz de confusão em contagem e proporção | atendido | `Tema05_GUIDE_Triagem` 4.4 |
| 3 | Conclusão sobre o erro TP → FP | parcial | Matriz gerada; campo **Conclusão:** vazio |
| 4 | FP-Growth, K-Prototypes e validação a posteriori | não atendido | Seção 5 só planejada |

**Leitura consolidada:** 10 dos 14 critérios foram atendidos, 1 está parcial e 3 não foram
atendidos. O núcleo do trabalho, a classificação supervisionada com proteção aos ataques
reais, está entregue e avaliado no teste. A parte não supervisionada ficou como próxima etapa.

### Critérios não atendidos

| Critério | Causa | Natureza |
|:---|:---|:---|
| Conclusão sobre o erro TP → FP | Os campos **Conclusão:** do notebook não foram preenchidos | Pendência de redação |
| Parte não supervisionada | A seção 5 só descreve o plano | Mudança de escopo / prazo |

## Revisão do processo

- **O que funcionou:**
    - Verificar nos dados em que nível o rótulo é consistente, em vez de confiar na
      documentação.
    - Validação agrupada por incidente.
    - Teste guardado até o fim.
    - Pipelines com o pré-processamento dentro do fold.
    - Coluna de ruído no V de Cramér para mostrar o efeito da cardinalidade.
- **O que atrasou:** a base tem 3,4 GB em memória. A leitura leva até 8 minutos e a limpeza
  exige memória para duas cópias.
- **O que foi esquecido ou ficou pela metade:**
    - A validação usou 30% dos incidentes, e não a base inteira.
    - A validação não separa organizações.
    - O modelo final não foi salvo.
    - Os notebooks `02` a `06` do template ficaram no workspace sem adaptação.

## Próximas etapas

!!! info "Decisão"
    - [ ] **Implantar**: seguir para [Implementação](implementacao.md)
    - [x] **Iterar**: fechar as pendências abaixo antes de considerar a implantação
    - [ ] **Encerrar**

| Ação | Responsável | Prazo |
|:---|:---|:---|
| Preencher os campos **Conclusão:** do `Tema05_GUIDE_Triagem` | Equipe | <span style="color:red">**data**</span> |
| Rodar a comparação com `FRACAO_INCIDENTES = 1.0` | Equipe | <span style="color:red">**data**</span> |
| Avaliar a validação agrupada por `OrgId` | Equipe | <span style="color:red">**data**</span> |
| Implementar a seção 5 (FP-Growth e K-Prototypes) | Equipe | <span style="color:red">**data**</span> |
| Remover ou adaptar os notebooks `02` a `06` do template | Equipe | <span style="color:red">**data**</span> |
