# Status do projeto

Situação em 19/12/2026.

???+ abstract "Fase 1: Preparação do ambiente"
    - [x] Configurar o workspace do Databricks, o catálogo e o volume de dados
    - [x] Preparar os notebooks para rodar no computador local e no Databricks

???+ abstract "Fase 2: Entendimento de negócio"
    - [x] Definir o objetivo: classificar incidentes protegendo os `TruePositive`
    - [x] Definir as métricas e propor metas numéricas
    - [ ] Validar as metas com o SOC (no trabalho, com o professor)

???+ abstract "Fase 3: Entendimento dos dados"
    - [x] Gerar o dicionário de dados (`00-dicionario-dados-ajustado`)
    - [x] Confirmar a chave do incidente e a consistência do rótulo
    - [x] Investigar nulos e códigos reservados
    - [x] Realizar a análise exploratória (`01-analise-exploratoria-ajustado`)

???+ abstract "Fase 4: Preparação dos dados"
    - [x] Tratar treino e teste com as mesmas regras (`02_ajustes_dados_Ajustado`)
    - [x] Retirar do treino os incidentes com alertas do teste
    - [x] Montar uma linha por incidente (`03_preparacao_Ajustado`)

???+ abstract "Fase 5: Modelagem"
    - [x] Testar a classificação por alerta (`Tema05_GUIDE_Triagem`)
    - [x] Comparar cinco modelos com validação pelo tempo (`04-1-modelagem-classificacao`)
    - [ ] Parte não supervisionada (FP-Growth e K-Prototypes)

???+ abstract "Fase 6: Avaliação"
    - [x] Avaliar o melhor modelo no teste oficial, com intervalos de confiança (`05-avaliacao`)
    - [x] Definir a política de alarme
    - [x] Escrever a conclusão sobre o erro TP → FP

???+ abstract "Fase 7: Implementação"
    - [x] Salvar o modelo e a política de alarme
    - [x] Simular o serviço, a fila do analista e o monitoramento (`06-implantacao`)
    - [x] Montar o painel dos resultados em Streamlit
    - [ ] Registrar no MLflow e agendar no Databricks
    - [x] Produzir esta documentação
