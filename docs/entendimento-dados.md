# Entendimento dos dados

Esta página responde a três perguntas sobre a base: **o que existe**, **em que qualidade** e
**o que isso impede ou permite**. Os números vêm dos notebooks `00-dicionario-dados-ajustado`,
`01-analise-exploratoria-ajustado` e `02_ajustes_dados_Ajustado`, e da investigação dos nulos do
`Tema05_GUIDE_Triagem`.

## Dados iniciais

`GUIDE_Train.csv`: 9.516.837 evidências e 45 colunas (ver [Fonte dos dados](fonte-dados.md)).
O teste (`GUIDE_Test.csv`) não entra na análise exploratória. O notebook 02 só confere a estrutura e
a qualidade dele e os registros em comum com o treino.

## Dicionário de dados

Gerado pelo `00-dicionario-dados-ajustado` e gravado em `dicionario.csv`. Os tipos seguem a
classificação do notebook: identificadores codificados como inteiro são **nominais**, nunca
contínuos.

| Coluna | Descrição | Tipo | Distintos | % nulos | % ausentes |
|:---|:---|:---|--:|--:|--:|
| `Id` | Identificador do incidente; equivale ao par OrgId + IncidentId (não é da linha) | Nominal | 730.778 | 0 | 0 |
| `OrgId` | Organização (locatário) à qual o alerta pertence | Nominal | 5.769 | 0 | 0 |
| `IncidentId` | Número do incidente DENTRO da organização: repete entre organizações, então a chave é OrgId + IncidentId; o rótulo (IncidentGrade) é único por incidente | Nominal | 466.151 | 0 | 0 |
| `AlertId` | Alerta ao qual a evidência está vinculada (um alerta pode estar em vários incidentes) | Nominal | 1.265.644 | 0 | 0 |
| `Timestamp` | Instante da evidência, em ISO-8601 (UTC) | Temporal | 760.944 | 0 | 0 |
| `DetectorId` | Detector (análise) que gerou o alerta | Nominal | 8.428 | 0 | 0 |
| `AlertTitle` | Título padronizado do tipo de alerta | Nominal | 86.149 | 0 | 0 |
| `Category` | Categoria do alerta (ex.: InitialAccess, Exfiltration) | Nominal | 20 | 0 | 0 |
| `MitreTechniques` | Técnicas MITRE ATT&CK associadas ao alerta (ex.: T1189) | Nominal | 1.193 | 57,46 | 57,46 |
| `IncidentGrade` | Variável alvo: gravidade do incidente, do menor para o maior (FalsePositive < BenignPositive < TruePositive) | Ordinal | 3 | 0,54 | 0,54 |
| `ActionGrouped` | Ação de resposta agrupada tomada sobre o incidente (ex.: ContainAccount) | Nominal | 3 | 99,41 | 99,41 |
| `ActionGranular` | Ação de resposta detalhada tomada (ex.: account password changed) | Nominal | 16 | 99,41 | 99,41 |
| `EntityType` | Tipo da entidade de evidência (ex.: Ip, File, Account) | Nominal | 33 | 0 | 0 |
| `EvidenceRole` | Papel da evidência no alerta (ex.: Related) | Nominal | 2 | 0 | 0 |
| `DeviceId` | Dispositivo envolvido na evidência (ID codificado) | Nominal | 75.825 | 0 | 96,19 |
| `Sha256` | Hash SHA-256 do arquivo da evidência (codificado) | Nominal | 106.415 | 0 | 92,3 |
| `IpAddress` | Endereço IP da evidência (codificado) | Nominal | 285.956 | 0 | 77,12 |
| `Url` | URL da evidência (codificada) | Nominal | 123.251 | 0 | 92,83 |
| `AccountSid` | Identificador de segurança (SID) da conta (codificado) | Nominal | 358.400 | 0 | 76,31 |
| `AccountUpn` | Nome principal do usuário (UPN) da conta (codificado) | Nominal | 530.182 | 0 | 63,6 |
| `AccountObjectId` | ObjectId da conta no diretório (codificado) | Nominal | 343.515 | 0 | 76,56 |
| `AccountName` | Nome da conta (codificado) | Nominal | 368.249 | 0 | 75,13 |
| `DeviceName` | Nome do dispositivo (codificado) | Nominal | 114.540 | 0 | 92,67 |
| `NetworkMessageId` | Identificador da mensagem de rede/e-mail (codificado) | Nominal | 375.195 | 0 | 87,82 |
| `EmailClusterId` | Cluster de e-mails ao qual a mensagem pertence (codificado) | Nominal | 26.474 | 98,98 | 98,98 |
| `RegistryKey` | Chave de registro do Windows da evidência (codificada) | Nominal | 1.340 | 0 | 99,82 |
| `RegistryValueName` | Nome do valor de registro da evidência (codificado) | Nominal | 524 | 0 | 99,95 |
| `RegistryValueData` | Dado do valor de registro da evidência (codificado) | Nominal | 698 | 0 | 99,94 |
| `ApplicationId` | Aplicativo da evidência (codificado) | Nominal | 1.727 | 0 | 97,76 |
| `ApplicationName` | Nome do aplicativo da evidência (codificado) | Nominal | 2.680 | 0 | 97,7 |
| `OAuthApplicationId` | Aplicativo OAuth da evidência (codificado) | Nominal | 702 | 0 | 99,97 |
| `ThreatFamily` | Família de malware associada à evidência (ex.: CymRan) | Nominal | 1.745 | 99,21 | 99,21 |
| `FileName` | Nome do arquivo da evidência (codificado) | Nominal | 222.084 | 0 | 89,19 |
| `FolderPath` | Caminho do arquivo da evidência (codificado) | Nominal | 87.831 | 0 | 90,8 |
| `ResourceIdName` | Recurso de nuvem da evidência (codificado) | Nominal | 2.308 | 0 | 99,91 |
| `ResourceType` | Tipo do recurso de nuvem (ex.: Virtual Machine) | Nominal | 25 | 99,93 | 99,93 |
| `Roles` | Papéis atribuídos à entidade (ex.: Contextual) | Nominal | 10 | 97,71 | 97,71 |
| `OSFamily` | Família do sistema operacional do dispositivo (codificado) | Nominal | 5 | 0 | 97,96 |
| `OSVersion` | Versão do sistema operacional (codificada; a ordem das versões se perdeu) | Nominal | 57 | 0 | 97,96 |
| `AntispamDirection` | Direção da mensagem de e-mail (Inbound/Outbound) | Nominal | 3 | 98,14 | 98,14 |
| `SuspicionLevel` | Nível de suspeita (Suspicious < Incriminated) | Ordinal | 2 | 84,83 | 84,83 |
| `LastVerdict` | Veredito final da análise (ex.: Suspicious) | Nominal | 3 | 76,52 | 76,53 |
| `CountryCode` | País do IP da evidência (codificado): origem da conexão, não o alvo | Nominal | 235 | 0 | 92,12 |
| `State` | Estado do IP da evidência (codificado) | Nominal | 1.367 | 0 | 93,35 |
| `City` | Cidade do IP da evidência (codificado) | Nominal | 9.341 | 0 | 93,34 |

**% nulos** é o que o arquivo declara; **% ausentes** inclui o código reservado para "não
informado". Nas colunas com código reservado, ele não conta entre os distintos.

## Variável alvo

A proporção das classes depende da unidade. O modelo classifica **incidentes**:

| Classe | % dos incidentes rotulados | Evidências | % das evidências |
|:---|--:|--:|--:|
| `BenignPositive` | 49,0 | 4.110.817 | 43,20 |
| `FalsePositive` | 30,4 | 2.031.967 | 21,35 |
| `TruePositive` | 20,6 | 3.322.713 | 34,91 |
| sem rótulo | — (23.670 incidentes) | 51.340 | 0,54 |

As classes são desbalanceadas, mas nenhuma é rara: a acurácia engana, e o F1 macro é a métrica
principal.

## Em que nível o rótulo é consistente

A documentação da base diz que o rótulo é do incidente. Os notebooks 00 e 02 confirmam, **desde que
a chave seja a certa**:

| Chave | Incidentes | Com rótulos conflitantes |
|:---|--:|--:|
| `IncidentId` | 466.151 | 96.806 (20,77%) |
| **`OrgId` + `IncidentId`** | **730.778** | **0** |
| `Id` | 730.778 | 0 |

O `IncidentId` é numerado dentro de cada organização e se repete entre elas. Usado sozinho, junta
incidentes de empresas diferentes e cria conflitos que não existem. O `Id` equivale ao par `OrgId` +
`IncidentId`: identifica o incidente, e não a linha.

Já o **alerta** pode estar em vários incidentes: 295.643 dos 1.265.644 alertas aparecem em mais de
um, e 1.897 têm mais de um rótulo por isso.

**Consequência:** a unidade de análise é o **incidente**.

!!! note "Correção em relação à versão anterior"
    A versão 0.2 desta página dizia que 21,5% dos incidentes tinham rótulos misturados e, por isso,
    usava o alerta como unidade. Aquela conta usava só o `IncidentId`. O modelo feito com aquela
    premissa está em [Abordagem por alerta](abordagem-por-alerta.md).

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

### Ausência disfarçada de código

Em **24 colunas codificadas**, o maior código é também o mais frequente e significa "não informado".
Elas parecem 100% preenchidas, mas não são. Exemplos: `DeviceId = 98799` (96,19% das linhas),
`IpAddress = 360606` (77,12%), `CountryCode = 242` (92,12%) e `OSFamily = 5` (97,96%). O código é o
mesmo no treino e no teste, e vira nulo no notebook 02.

### Achados que mudam a análise

1. **A chave do incidente é `OrgId` + `IncidentId`.** Com ela, o rótulo é único por incidente.
2. **Treino e teste têm 257.060 alertas em comum.** Os 103.881 incidentes de treino que os contêm
   saem do treino (ver [Preparação](preparacao.md)).
3. **`ActionGrouped` e `ActionGranular` vazam o rótulo.** São ações de resposta, preenchidas depois
   da triagem, e ficam fora do modelo.
4. **A ausência é estrutural e, em 24 colunas, disfarçada.** Ela é declarada, não imputada.
5. **Identificadores codificados como inteiro são nominais.** Não entram no modelo como números;
   viram contagem de valores distintos.

## Limitações

- Uma mesma organização pode aparecer no treino e no teste, então o desempenho para organizações
  nunca vistas não foi medido. As três maiores somam 13,6% das evidências.
- As colunas codificadas não podem ser interpretadas: um `AlertTitle` ou `DetectorId` aparece
  só como número.
- O período vai de novembro de 2023 a junho de 2024, mas 98,3% dos incidentes começam em junho de
  2024. Mudanças de comportamento ao longo do tempo estão pouco representadas.
