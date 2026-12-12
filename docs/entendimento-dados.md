# Entendimento dos dados

Esta página responde a três perguntas sobre a base: **o que existe**, **em que qualidade** e
**o que isso impede ou permite**. Os números vêm dos notebooks `00-dicionario-dados-ajustado` e
`Tema05_GUIDE_Triagem` (seções 1 e 2), executados sobre `GUIDE_Train.csv`.

## Dados iniciais

`GUIDE_Train.csv`: 9.516.837 evidências e 45 colunas (ver [Fonte dos dados](fonte-dados.md)).
O teste (`GUIDE_Test.csv`) não é explorado: fica guardado até a avaliação final, para que
nenhuma decisão seja tomada olhando o teste.

## Dicionário de dados

Gerado pelo `00-dicionario-dados-ajustado` e gravado em `dicionario.csv`. Os tipos seguem a
classificação do notebook: identificadores codificados como inteiro são **nominais**, nunca
contínuos.

| Coluna | Descrição | Tipo | Distintos | % ausente |
|:---|:---|:---|--:|--:|
| `Id` | Identificador da evidência (linha) | Nominal | 730.778 | 0 |
| `OrgId` | Organização (locatário) dona do alerta | Nominal | 5.769 | 0 |
| `IncidentId` | Incidente ao qual o alerta pertence | Nominal | 466.151 | 0 |
| `AlertId` | Alerta ao qual a evidência pertence | Nominal | 1.265.644 | 0 |
| `Timestamp` | Instante da evidência (ISO-8601, UTC) | Temporal | 760.944 | 0 |
| `DetectorId` | Detector que gerou o alerta | Nominal | 8.428 | 0 |
| `AlertTitle` | Título padronizado do tipo de alerta | Nominal | 86.149 | 0 |
| `Category` | Categoria do alerta (ex.: InitialAccess) | Nominal | 20 | 0 |
| `MitreTechniques` | Técnicas MITRE ATT&CK do alerta | Nominal | 1.193 | 57,46 |
| `IncidentGrade` | **Alvo**: FalsePositive < BenignPositive < TruePositive | Ordinal | 3 | 0,54 |
| `ActionGrouped` | Ação de resposta agrupada (ex.: ContainAccount) | Nominal | 3 | 99,41 |
| `ActionGranular` | Ação de resposta detalhada | Nominal | 16 | 99,41 |
| `EntityType` | Tipo da entidade (ex.: Ip, File, Account) | Nominal | 33 | 0 |
| `EvidenceRole` | Papel da evidência no alerta (Related, Impacted) | Nominal | 2 | 0 |
| `DeviceId` | Dispositivo (codificado) | Nominal | 75.826 | 0 |
| `Sha256` | Hash do arquivo (codificado) | Nominal | 106.416 | 0 |
| `IpAddress` | Endereço IP (codificado) | Nominal | 285.957 | 0 |
| `Url` | URL (codificada) | Nominal | 123.252 | 0 |
| `AccountSid` | SID da conta (codificado) | Nominal | 358.401 | 0 |
| `AccountUpn` | UPN da conta (codificado) | Nominal | 530.183 | 0 |
| `AccountObjectId` | ObjectId da conta (codificado) | Nominal | 343.516 | 0 |
| `AccountName` | Nome da conta (codificado) | Nominal | 368.250 | 0 |
| `DeviceName` | Nome do dispositivo (codificado) | Nominal | 114.541 | 0 |
| `NetworkMessageId` | Mensagem de rede/e-mail (codificada) | Nominal | 375.196 | 0 |
| `EmailClusterId` | Cluster de e-mails (codificado) | Nominal | 26.474 | 98,98 |
| `RegistryKey` | Chave de registro do Windows (codificada) | Nominal | 1.341 | 0 |
| `RegistryValueName` | Nome do valor de registro (codificado) | Nominal | — | 0 |
| `RegistryValueData` | Dado do valor de registro (codificado) | Nominal | — | 0 |
| `ApplicationId` | Aplicativo (codificado) | Nominal | — | 0 |
| `ApplicationName` | Nome do aplicativo (codificado) | Nominal | — | 0 |
| `OAuthApplicationId` | Aplicativo OAuth (codificado) | Nominal | — | 0 |
| `ThreatFamily` | Família de malware (ex.: Phish) | Nominal | 1.745 | 99,2 |
| `FileName` | Nome do arquivo (codificado) | Nominal | — | 0 |
| `FolderPath` | Caminho do arquivo (codificado) | Nominal | — | 0 |
| `ResourceIdName` | Recurso de nuvem (codificado) | Nominal | — | 0 |
| `ResourceType` | Tipo do recurso de nuvem (ex.: Virtual Machine) | Nominal | 25 | 99,9 |
| `Roles` | Papéis da entidade (ex.: Contextual) | Nominal | 10 | 97,7 |
| `OSFamily` | Família do sistema operacional (codificado) | Nominal | — | 0 |
| `OSVersion` | Versão do sistema operacional (codificado) | Nominal | — | 0 |
| `AntispamDirection` | Direção do e-mail (Inbound, Intraorg, Outbound) | Nominal | 5 | 98,1 |
| `SuspicionLevel` | Nível de suspeita (Suspicious, Incriminated) | Nominal | 2 | 84,8 |
| `LastVerdict` | Veredito da análise (ex.: Malicious) | Nominal | 5 | 76,5 |
| `CountryCode` | País (codificado) | Nominal | — | 0 |
| `State` | Estado (codificado) | Nominal | — | 0 |
| `City` | Cidade (codificado) | Nominal | — | 0 |

Os valores marcados com "—" estão em `dicionario.csv`, mas não foram exibidos na tela do
notebook.

## Variável alvo

Distribuição de `IncidentGrade` no nível de **evidência** (seção 1.3 do `Tema05_GUIDE_Triagem`):

| Classe | Evidências | % |
|:---|--:|--:|
| `BenignPositive` | 4.110.817 | 43,20 |
| `TruePositive` | 3.322.713 | 34,91 |
| `FalsePositive` | 2.031.967 | 21,35 |
| sem rótulo | 51.340 | 0,54 |

Depois da limpeza e da agregação por alerta, a distribuição muda para **43,1% TP, 36,7% BP e
20,2% FP** (ver [Preparação](preparacao.md)). As classes são desbalanceadas, mas nenhuma é
rara: a acurácia engana, e o F1 macro é a métrica principal.

## Em que nível o rótulo é consistente

A documentação da base diz que o rótulo é do incidente. A seção 1.5 do `Tema05_GUIDE_Triagem`
verificou isso nos dados:

| Nível | Com um único rótulo | Com rótulos conflitantes |
|:---|--:|--:|
| Incidente | 78,5% | 21,5% (ex.: 8,18% BP + FP, 5,41% BP + TP, 4,50% os três) |
| Alerta | 99,84% (1.263.578) | 0,16% (2.066 alertas) |

!!! note "Diferença entre os notebooks"
    O `01-analise-exploratoria-ajustado` mede o mesmo fenômeno e chega a 99,85% dos alertas com
    rótulo único e 20,8% dos incidentes com rótulos misturados. A pequena diferença vem do
    tratamento das linhas sem rótulo: o `Tema05_GUIDE_Triagem` conta o vazio como um rótulo à
    parte. A conclusão é a mesma.

**Consequência:** a unidade de análise é o **alerta**, e não o incidente. Os poucos alertas
conflitantes recebem o rótulo do pior caso (TP > BP > FP).

## Qualidade dos dados

### Colunas com nulos

Dez colunas, além do alvo, têm valores ausentes (seção 2 do `Tema05_GUIDE_Triagem`):

| Coluna | % nulos | Preenchidos | Valores mais comuns |
|:---|--:|--:|:---|
| `ResourceType` | 99,9 | 7.075 | Virtual Machine, Key Vault, App Service |
| `ActionGrouped` | 99,4 | 56.064 | ContainAccount, IsolateDevice |
| `ActionGranular` | 99,4 | 56.064 | update stsrefreshtokenvalidfrom, account password changed |
| `ThreatFamily` | 99,2 | 74.881 | Phish, Malgent, Donoff |
| `EmailClusterId` | 99,0 | 96.812 | — |
| `AntispamDirection` | 98,1 | 177.302 | Inbound, Intraorg, Outbound |
| `Roles` | 97,7 | 218.151 | Contextual, Destination, Suspicious |
| `SuspicionLevel` | 84,8 | 1.444.129 | Suspicious, Incriminated |
| `LastVerdict` | 76,5 | 2.234.265 | Suspicious, Malicious, NoThreatsFound |
| `MitreTechniques` | 57,5 | 4.048.451 | T1078;T1078.004, T1566.002, T1566 |

A seção 2.3 cruzou o preenchimento com o `EntityType` e mostrou que a ausência é
**estrutural**: colunas de e-mail só se aplicam a entidades de e-mail, colunas de registro só
a evidências de registro, e assim por diante. Não é dado perdido.

### NaN disfarçado nas colunas de ID

Nas 17 colunas de ID (`DeviceId`, `IpAddress`, `AccountName`, `Url`, `City` etc.), um único
valor ocupa mais de 50% das linhas. A seção 2.5 trata esse valor como **"ausente"**: ele
representa "não se aplica", e não uma entidade real. Exemplos: `OSFamily = 5`,
`OSVersion = 66`, `CountryCode = 242`, `DeviceId = 98799`.

### Achados que mudam a análise

1. **Rótulo consistente só no alerta.** 21,5% dos incidentes têm rótulos misturados, contra
   0,16% dos alertas. Por isso a modelagem usa um registro por alerta.
2. **`ActionGrouped` e `ActionGranular` vazam o rótulo.** São a ação de resposta, preenchida
   depois da triagem, então são removidas.
3. **Ausência estrutural.** `SuspicionLevel` e `LastVerdict` vazios significam "não avaliado"
   e viram a categoria `Nenhum`. `ThreatFamily` vira uma flag de presença.
4. **Placeholders nos IDs.** O valor dominante de cada ID é tratado como ausente antes de
   contar entidades reais por alerta.
5. **Identificadores codificados como inteiro.** Colunas como `DeviceId` e `IpAddress` têm tipo
   `int64`, mas são nominais. Não podem entrar no modelo como números contínuos.
6. **IDs de incidente repetem entre organizações** (28,16%). A chave correta é
   `OrgId` + `IncidentId`.

## Limitações

- A validação separa **incidentes**, não organizações. Uma mesma organização pode aparecer no
  treino e na validação, então o desempenho para organizações nunca vistas não foi medido.
  O `01-analise-exploratoria-ajustado` recomenda separar por `OrgId` (as três maiores organizações têm
  13,6% das evidências).
- As colunas codificadas não podem ser interpretadas: um `AlertTitle` ou `DetectorId` aparece
  só como número.
- O `Timestamp` cobre sete meses. Mudanças de comportamento depois de junho de 2024 não estão
  representadas.
