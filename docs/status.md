# Status do projeto

???+ abstract "Fase 1: Preparação do ambiente"
    - [x] Configurar o workspace do Databricks (pasta `ML Trabalho`)
    - [x] Criar o catálogo `mltrabalho` e o volume `raw.databaseraw`
    - [x] Carregar `GUIDE_Train.csv` e `GUIDE_Test.csv` no volume

???+ abstract "Fase 2: Entendimento de negócio"
    - [x] Definir o objetivo: classificar alertas protegendo os `TruePositive`
    - [x] Definir as métricas (F1 macro e recall de `TruePositive`)

???+ abstract "Fase 3: Entendimento dos dados"
    - [x] Gerar o dicionário de dados (`00-dicionario-dados-ajustado`)
    - [x] Verificar a hierarquia e a consistência do rótulo
    - [x] Investigar nulos e placeholders
    - [x] Realizar a análise exploratória completa (`01-analise-exploratoria-ajustado`)
    - [ ] Preencher os campos **Conclusão:** do `Tema05_GUIDE_Triagem`

???+ abstract "Fase 4: Preparação dos dados"
    - [x] Definir as regras de limpeza
    - [x] Agregar evidências por alerta
    - [x] Aplicar a mesma preparação no teste e conferir a separação dos incidentes
    - [ ] Adaptar o `2-ajustes-dados-ajustado` à base GUIDE (em andamento)

???+ abstract "Fase 5: Modelagem"
    - [x] Desenhar o experimento (`GroupKFold` por incidente)
    - [x] Treinar e comparar cinco modelos
    - [ ] Repetir a comparação com 100% dos incidentes (hoje 30%)

???+ abstract "Fase 6: Avaliação"
    - [x] Avaliar o melhor modelo no teste oficial
    - [x] Produzir a matriz de confusão e a importância das variáveis
    - [ ] Escrever a conclusão sobre o erro TP → FP

???+ abstract "Fase 7: Implementação"
    - [ ] Parte não supervisionada (FP-Growth e K-Prototypes)
    - [ ] Salvar o modelo e as previsões
    - [x] Produzir esta documentação
