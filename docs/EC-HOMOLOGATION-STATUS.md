# EC-Homologation — registro operacional
29/12/2026 — Paper 26.4.1 build 93. Política: EC-HOMOLOGATION.md.
## Evidências confirmadas
| Plugin | Estado | Nível | Run |
|---|---|---|---|
| InventoryRollbackPlus 1.8.6 com probe de versão | experimental aprovado | N2 sintético, inclusive misto | 52587364785 |
| Geyser commit 1e292fe20d4a38bf5230cb49df1ebfa85af50a12 + Cloud PR175 0f0700efc48332de8a59d9badb9b14ace776a0de | experimental aprovado | N1 isolado e misto | 52587364785 |
| Floodgate | aprovado no grupo experimental | N1 | 52587364785 |
| CraftEngine | aprovado | N1 | 52409308979 |
| BKCommonLib | experimental aprovado | N1 | 52409308979 |
| TrainCarts | aprovado no grupo experimental | N1 | 52409308979 |
| Skript, SkBee, Skript-LuckPerms, Skript-Reflect, Skript-Variables, Skript-WorldEdit, Skript-YAML | aprovados no grupo experimental | N1 | 52409308979 |
| Skript-Particle com relocação legada de bStats no Skript | aprovado no grupo experimental | N1 | 52409897475 |
## Pendências
- Geyser oficial sem patch: bloqueado por Brigadier; controle negativo esperado.
- Geyser corrigido: comandos, sugestões, login Bedrock e gameplay ainda não comprovados.
- InventoryRollbackPlus: restauração com jogador real ainda não comprovada.
- FAWE, BetterHud, Vault, PetHorses, Rituals: investigação/revalidação.
- Terra2.0, AeternumSeasons, AeternumCustomPortal, EtherFauna, ZioIA, scripts próprios: aguardam homologação.
- Demais entradas do catálogo de 108: reconciliar individualmente com logs; não certificar os 59 preliminares sem evidência.
## Próxima fila
FAWE e BetterHud em paralelo, dependências e PetHorses; depois projetos próprios e integração. Preservar resultados existentes por combinação de artefatos. Nenhum JAR de terceiros publicado, nenhuma alteração em produção.
## Evidência principal
https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52587364785
Jobs aprovados: 162719609253, 162719609854, 162719610206.

## Reconciliação parcial de 30/12/2026

[Revalidação oficial 52715970550](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52715970550) no Paper 26.4.1 #93 BETA, SHA-256 ba670a4a7c901911a4c54a5ac234c20428db3ea5c50bacb11ca2c5d614f12d5f.

[Índice por artefato e job](EC-STOCK.tsv) com 72 observações Modrinth de 57 nomes. Cada grupo identifica a composição testada no workflow compat-264-stock-revalidation. A coluna job corresponde ao sufixo /job/ID do link do run. O índice cobre linhas com versão, ID e SHA-512 disponíveis. Não é o inventário de produção.

29 nomes distintos com evidência N1 em grupo nos quatro jobs verdes, com versão no enable, marcador individual, status Java, parada limpa e sem ERROR no log consultado. Próxima etapa para esses grupos é N2 por responsabilidade com persistência. Nos demais, isolar cada falha antes de atribuí-la aos demais componentes. Nenhuma soma com os resultados experimentais anteriores.

- Vault sem SHA-256 upstream no job 163149559886. Manter verificação e buscar distribuição oficial verificável.
- FastLoginPlus requer modo offline no job 163149559952. Investigar em ambiente isolado sem alterar autenticação de produção.
- Rituals falhou ao interpretar opções de partículas no job 163149560016. Verificar versão e comandos do datapack.
- Skript e transporte oficiais falharam. Preservar controles experimentais 162117092564, 162119054947 e 162117093007.
- Run 52587364785, Geyser experimental 2.13.0-SNAPSHOT com Floodgate 2.2.5 b143. SHA-256 isolado 276c549ae936ed5a1d81331397283bbdb173b56ff8b98f4595334a76d1d9614d (job 162719609854) e misto 1716b3ba1ddd56ec1d03c0aa26b05544c5d6c43706bbec52367ed5258d8a477e (162719610206). Revalidar cada binário. No misto, InventoryRollbackPlus 1.8.6 experimental 9a34139a2e855587b438b1e1edc203e4bafbe7aadc6dbb48bdcf218eea58f369 passou cinco testes de serialização e leitura de PlayerData antes e depois do reinício.

### [Ciclo 52724047943](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52724047943)

- BetterModel 3.10.0-SNAPSHOT-566 N1 sem patch isolado (163176726221) e junto do CraftEngine 26.12.2 (163176726159). Próximo teste deve carregar um modelo sintético, criar item e verificar persistência após reinício. Renderização e interação exigem clientes em N3.
- Ponte oficial 163176726528 bloqueada por Brigadier e aviso de compatibilidade ViaVersion 1185. Comparar com [1187](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52724400950), candidato Modrinth TfM1sYji identificado no job 162983832657. Não suprimir avisos.
- InventoryRollbackPlus 163176726034 sem candidato Modrinth que declare 26.4.1. Nenhum novo JAR testado nesse job. Manter N2 experimental, validar restauração com jogador.
- FAWE 2.16.3 isolado 163176726045 terminou em NoCapablePlatformException. Investigar falha inicial de registro da plataforma antes de modificar adaptador.
- BetterHud 2.2.0-SNAPSHOT-449 isolado 163176726145 falhou no enable com lateinit property nms has not been initialized. Verificar seleção de implementação NMS no código original.

### Instalação e reversão propostas

Bloquear implantação até completar inventário, testes funcionais, integrações e autorização N4. Antes da janela, fechar gravações e criar snapshot consistente de servidor, Java, plugins originais, configurações, mundos, dados e bancos. Restaurar em ambiente segregado e verificar integridade. Preparar versões pelos hashes aprovados e registrar migrações. Subir dependências e consumidores em cópia, comparar inventários, permissões, modelos e conexões Java e Bedrock. Em caso de falha, impedir novas gravações, preservar logs, parar a instância e restaurar o conjunto inteiro do mesmo ponto, inclusive banco. Repetir verificações antes de reabrir.

### Continuidade

[EtherNMS 52724400951](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52724400951/job/163177931743) compilado e testado em Java 25 com assertions. O teste cobre a fundação de linkage. Ainda é necessário validar assinaturas no Paper real e integrar consumidores explicitamente.

FAWE após EC-P020, comparar 163176725701 com 162942606967. Conferir assinaturas de ServerLevel, ChunkAccess, ProblemReporter e pós-processamento contra mappings da build alvo. Manter o adaptador dedicado. No workflow upstream-fixes, o disparo manual executa a matriz ampla. O push do arquivo executa o trio ViaVersion 1187.

ViaVersion 5.13.3-SNAPSHOT+1187 isolado, job 163177931635, bloqueado pelo aviso de ausência de versões compatíveis mesmo com reconhecimento nativo 26.4.1 (779). O próprio log indica suporte a clientes mais novos e necessidade de ViaBackwards para antigos. Verificar protocolos exigidos no inventário pré-atualização e testar conexões reais separadamente do diagnóstico Brigadier. Preservar o controle negativo. Conferir jobs 163177931251, 163177931687 e 163176726455 na retomada.

### [Triagem sequencial](EC-QUARENTENA.md)

Primeiro [run 52727055178](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52727055178/job/163186876777) com catálogo parcial de 87 candidatos. Usar um único servidor por vez também nos reparos. Não repetir a matriz antiga por alteração.

Resultados anteriores conferidos. Com ViaVersion 1187 a ponte oficial registrou falhas de Brigadier e aviso ViaVersion (163177931251). As pontes experimentais com 1185 e 1187 (163176726455 e 163177931687) continuaram bloqueadas pelo aviso de tradução. Investigar protocolos de cliente e testar sugestões reais. FAWE 163176725701 repetiu erros de compilação no construtor ServerLevel e no PaperweightPostProcessor. Não há binário experimental aprovado.

[84 entradas verificadas](EC-52727055178.tsv) no job 163186876777. FAWE 2.16.3 caiu no conjunto e sozinho com NoCapablePlatformException. Retidos por dependência BetterStructures, FastAsyncVoxelSniper, Skript-WorldEdit, WorldEditSelectionViewer e WorldGuard. Os 78 restantes atingiram Done e receberam stop, com falhas de enable, comandos e compatibilidade. Nenhuma aprovação coletiva. Investigar BetterHud, InventoryRollbackPlus, Skript e addons, CustomJukebox, Multiverse-Portals, TrainCarts, Rituals e a ponte.

Ausências identificadas no lote de 87 candidatos. Vault sem digest oficial, BKCommonLib com lista de dependências não aceita pelo leitor do laboratório e MiniMOTD com release ambíguo. Revalidar o leitor corrigido e o pin Paper Ch5nDFAs em grupo focado. Preservar os controles anteriores.

[Reparo focado 52728321815](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52728321815/job/163191158493) após tentativa 52728174446. Corrigidos leitor de listas de objetos Paper e pin do MiniMOTD. Apenas três downloads de plugins, três entradas no Paper, Done e stop. BKCommonLib 2.0.6 declarou incompatibilidade com 26.4.1 e Train_Carts 2.0.5 não carregou. Os marcadores presentes não anulam os ERROR. Não aprovar MiniMOTD pelo grupo. Próximo ciclo deve comparar atualização oficial com o controle experimental de transporte e testar MiniMOTD isoladamente. Manter FAWE como prioridade de queda, preservar dependentes para reintegração e usar scripts/quarantine-focus.txt para as próximas tentativas.

MiniMOTD 2.2.5 oficial Ch5nDFAs, SHA-256 a1f5bff3abf4c9c90bd4417ce26612e621c83a1564f3fc7aa39848996cbea6c6, sem dependências obrigatórias declaradas. N1 isolado sem patch em Paper 26.4.1 #93, run 52729794979 job 163196129688. Inicialização, consulta Java e parada limpa. Metadados não anunciam o alvo. Avançar para teste de mensagem e persistência.

MiniMOTD 2.2.5, mesmo artefato e Paper acima. N2 sintético isolado aprovado sem patch para mensagem Java e persistência. [Run 52729987946, job 163196785428](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52729987946/job/163196785428). Partida inicial limpa e duas reinicializações com marcador EtherCraftLab2641 presente na resposta Java e no main.conf. Três encerramentos limpos. N3 pendente em conjunto com a ponte, verificar exibição nos clientes Java e Bedrock. Não repetir o N2 sem alteração relevante.

### Ponte oficial e persistência de modelos em Paper 26.4.1 #93

[52732088498 / 163203884257](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52732088498/job/163203884257) bloqueado. A combinação oficial sem ViaVersion chegou a Done, mas o Geyser 2.13.0-SNAPSHOT build 1359 apresentou ExceptionInInitializerError ao inicializar Brigadier e limitou sugestões. ViaVersion não é necessário para reproduzir a falha. Não retirar esse aviso do critério de teste.

[52732369112 / 163204825669](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52732369112/job/163204825669) N1 em grupo sem patch para Floodgate 2.2.5-SNAPSHOT b143, CraftEngine 26.12.2 e BetterModel 3.10.0-SNAPSHOT-566. Dois ciclos de inicialização, status Java e parada limpa. As três configurações e a chave sintética do Floodgate permaneceram idênticas após reinício. Evidência parcial de persistência. N2 funcional ainda pendente para criação e reabertura de itens e modelos e autenticação. N3 pendente para login e renderização.

SHA-256 dos JARs oficiais, mesmos binários em ambos os jobs exceto Geyser presente só no primeiro. Geyser configurado com autenticação Floodgate. Nenhuma dependência obrigatória adicional detectada nos descritores.

- BetterModel 3ce14195e8ee4094648299f870dad9c7e4b40f61f7ff51a776a60cbf442a46cf
- CraftEngine cfe90c308173270a21868a00f09522b66a0351045e0e63edd864b80911a393cc
- Geyser-Spigot 0303a7bbdab52ba7d8474b45aea3336119228687ef696cae9d95f397ba32695a
- floodgate 139e2cf7fbe5cc58f2533c1fc560395cbf1b7cd304667c6b19537e1486c628f1

Próximo ciclo deve comparar a ponte experimental Cloud PR175 com o mesmo par de modelos sem ViaVersion em um único job dedicado, preservando os alertas, e verificar comandos e sugestões. Não repetir o controle oficial sem mudança de artefato.

### Ponte experimental com modelos, 30/12/2026

[Run 52734477086, job 163211973117](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52734477086/job/163211973117) no Paper 26.4.1 #93. N1 experimental aprovado para o conjunto sem ViaVersion. Geyser-Spigot 2.13.0-SNAPSHOT fonte 1e292fe20d4a38bf5230cb49df1ebfa85af50a12 com Cloud PR175 0f0700efc48332de8a59d9badb9b14ace776a0de, SHA-256 37378217bc5bd8a4447c545c6871dea51b1fb3e79693a6ff53a8f45a23a29150. Floodgate b143, CraftEngine 26.12.2 e BetterModel 3.10.0-SNAPSHOT-566 mantiveram exatamente os hashes do controle oficial 52732088498. O aviso de Brigadier observado no controle não ocorreu com esta compilação. Revalidar qualquer binário diferente.

Duas partidas e paradas limpas, a segunda com BridgeProbe sintético. Evidência N2 parcial de console. Bukkit.dispatchCommand aceitou geyser help e CommandMap.tabComplete retornou help para geyser he. Não valida conteúdo da resposta, árvore Brigadier do cliente, permissões de jogador ou login. Nenhum JAR publicado.

N3 pendente. A fixture anterior usa Paper 26.3, Java 1.21.6 via ViaBackwards e Bedrock 1.26.70 offline. O pacote npm minecraft-data 3.120.0 consultado neste ciclo não lista o protocolo Java 779 na tabela pc/common/protocolVersions.json. Última versão estável listada 26.4 (778). Não falsificar o protocolo. Próxima etapa é avaliar cliente Java 26.4.1 nativo ou fixture Paper específica e testar permissões de jogador. Para Bedrock distinguir transporte sintético de autenticação real Floodgate. Enquanto isso avançar na fila de InventoryRollbackPlus e FAWE sem repetir a ponte idêntica.

### FAWE experimental EC-P021 e EC-P022 — 30/12/2026

Paper 26.4.1 #93. Consulta Modrinth sem versão que declare o alvo para FAWE 2.16.3 e InventoryRollbackPlus 1.8.6. Manter InventoryRollbackPlus em N2 experimental anterior, aguardando restauração com jogador. O repositório oficial do FAWE ainda termina no adaptador 26.3. O controle oficial 2.16.3 continua em quarentena pela queda reproduzida em 163186876777.

- [EC-P021 52737053312 / 163220680012](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52737053312/job/163220680012) compileJava passou. Fonte GPLv3 6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef. scripts/fawe_target.py gera cópia 26.4.1 do adaptador 26.3, ajusta ServerLevel, estruturas, API de fluidos e biomas, configuração legada e assinaturas removidas. EC-P022 restringe o novo adaptador ao world_version 5141 conferido no version.json do servidor Mojang SHA-1 20079a472e74225dc17f924ae69eb7710b372f58.
- [52737667593 / 163222731431](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52737667593/job/163222731431) falhou no verificador após inicialização limpa. O log registra PaperweightFaweAdapter, que instancia PaperweightAdapter no construtor. Corrigida a comparação exata do nome externo.
- [52738646930 / 163226010048](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52738646930/job/163226010048) FAWE Paper 2.16.4-SNAPSHOT SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4, mesmo hash nos dois jobs. N2 experimental isolado aprovado para edição simples. Três partidas e paradas limpas com seleção do adaptador v26_4_1. Primeiro ciclo sem probe. O segundo escreveu ouro via EditSession e verificou via Bukkit. O terceiro confirmou o ouro após reinício e restaurou ar via EditSession. Nenhum JAR publicado.

Próxima etapa em job sequencial separado: reintegrar WorldGuard com o mesmo FAWE experimental, evitando que o resolvedor baixe o original. Depois verificar BetterStructures, FastAsyncVoxelSniper, Skript-WorldEdit com Skript funcional e WorldEditSelectionViewer. Manter FAWE oficial em quarentena. Testar filas grandes, undo, fluidos, geração de estruturas, biomas e regeneração com seed antes de aprovação ampla. N3 e N4 pendentes. A rotina quarantine-focus padrão ainda seleciona o FAWE oficial.

### Reintegração sequencial de dependentes do FAWE

[52741538170 / 163235719311](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52741538170/job/163235719311) no Paper 26.4.1 #93, commit da4b8c7. FAWE experimental 2.16.4-SNAPSHOT EC-P022 com WorldGuard oficial 7.0.22. N2 sintético aprovado para as operações verificadas. A região WorldGuard reteve a flag BUILD=DENY e os pontos de limite testados após reinício, depois foi removida. O FAWE gravou ouro fora da região, verificou persistência e restaurou ar. Não foi simulada tentativa de construção por jogador dentro da região. Três ciclos limpos.

Na sequência, N1 do grupo com BetterStructures 2.7.19, FastAsyncVoxelSniper 3.3.0 e WorldEditSelectionViewer 1.5. Dependências satisfeitas pelo FAWE experimental. Testar geração, pincéis e exibição de seleção em N2/N3. BetterStructures 2.8.0 disponível no Modrinth, sem declaração explícita de 26.4.1 na consulta. Mantido o original do controle. Não substituir o FAWE oficial em produção.

SHA-256 e dependências diretas dos artefatos verificados no segundo lote

- BetterStructures (WorldEdit) e8833a399152e33cf6a5702270163540821bafbc3bcb5767365c690ef3bdabfb
- FAWE (sem dependência obrigatória declarada) ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4
- FastAsyncVoxelSniper (FastAsyncWorldEdit) c357d873f41d6d34b454def64fadc8c0e7cbd6bb6561eda041962d5472a3f41d
- WorldEditSelectionViewer (WorldEdit) abfa71a748cfbc25b61b60a053a931a9e3615c394395f07070431811261c9a5a
- WorldGuard (WorldEdit) 63cd44720f57312dc23bdeddab8996c4a9453f977ed7fece546fedb916e42291

[52742536342 / 163239091755](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52742536342/job/163239091755) no Paper 26.4.1 #93, commit ae4d10b. N1 experimental do trio, mesmo FAWE EC-P022 acima como provedor de WorldEdit, Skript 2.17.2 compilado da revisão 72c740067ca37fce2f975a3f3be0ebc182911660 SHA-256 00ead975fb0f4f9a683922bd306c1fbc47b8fe97b841feeae6e13cbf429e6e0a e Skript-WorldEdit 1.1.6 oficial SHA-256 77075a7a7856db568aac8afed18151ee620b84824e5b9b7ae65bd7527dbf36bd. Dependências Skript e WorldEdit satisfeitas. O comando sintético do Skript passou. Não exercita a sintaxe específica do addon. Não há atualização declarada para 26.4.1 nas versões Modrinth consultadas.

Os cinco consumidores retidos pela queda do FAWE original têm N1 com o experimental em grupos separados. Não há validação simultânea dos cinco. Próxima etapa: testar operações do addon via script sintético de seleção, persistência e undo, investigar BetterHud e Rituals se houver bloqueio. O perfil atual de fawe-target.yml usa o trio Skript. Para o controle de regiões usar o perfil sem FAWE_PROFILE. Preservar o SHA do FAWE e não repetir grupos inalterados.

### Skript-WorldEdit — seleção sintética e recuperação

[52743988567 / 163243995025](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52743988567/job/163243995025), commit a7316a3, Paper 26.4.1 #93. N2 experimental aprovado para operações de cuboide no console. Mesmo trio e mesmos SHA-256 de 52742536342 (FAWE EC-P022 2.16.4-SNAPSHOT, Skript 2.17.2 da revisão 72c7400, Skript-WorldEdit oficial 1.1.6 dependente de Skript e WorldEdit). Sintaxe conferida na tag 1.1.6 de cheeezburga/SkWE. O script contou quatro blocos de ar, aplicou ouro pela API do addon, contou quatro blocos de ouro, reiniciou, confirmou os quatro e restaurou ar. O ponto externo (2,310,1) ficou livre nas verificações. Duas paradas limpas com adaptador 26.4.1. A restauração foi uma segunda edição explícita. Seleção de jogador, sessões individuais e permissões aguardam N3.

[52745298092 / 163248436709](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52745298092/job/163248436709), commit 056b649. FAWE EC-P022 2.16.4-SNAPSHOT isolado, Paper 26.4.1 #93, SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4. N2 experimental adicional de undo nativo. O teste observou ar, colocou ouro via EditSession com histórico em memória e confirmou ouro antes de chamar edit.undo(destination). Bukkit confirmou ar ao final. Duas partidas e paradas limpas com adaptador correto. Não cobre histórico em disco, permissões ou undo de jogador.

Retomada: FAWE_PROFILE=undo no workflow fawe-target.yml. Perfil skript roda o teste do addon, perfil de regiões usa o caminho padrão. Evitar repetir sem alteração. Priorizar BetterHud e Rituals na fila de falhas comprovadas. FAWE experimental ainda exige cobertura de fluidos, regeneração, biomas e volume de edição. Produção e liberação N4 continuam bloqueadas.

### Rituals 2.1.34
[52746718620 / 163253169457](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52746718620/job/163253169457) N1 experimental isolado, Paper 26.4.1 #93. JAR oficial rMpM35EN SHA-256 8ad02d9e4cbf02e57dfb151d21aa0a70e609658f1fd786c37b84be559119c738. Duas inicializações e paradas limpas com datapack complementar scripts/rituals_probe.py. Corrigida chave Name para id na partícula de barreira e restaurada a conquista place_totem da revisão oficial 0cb63cc56c37f5f199f3a3e58557e4e68973887c. Controle 163186876777 falhou nas duas funções. Pendentes colocação, bloqueio e concessão com jogador e integrações opcionais Vault, PlaceholderAPI e LuckPerms.

### BetterHud — compilação de adaptador
Oficial 2.2.0-SNAPSHOT-449 VHVKage9 bloqueado em 163176726145. A seleção em BukkitBootstrapImpl.onLoad não reconhece 26.4.1 e o acesso posterior encontra nms sem inicialização. Fonte MIT toxicity188/BetterHud 8f4b11dc4ffb30aeb4fb35632bb6ec1734546d76. scripts/hud_target.py cria módulo dedicado sem substituir os antigos, Paper 26.4.1 #93, formato de recursos 104 confirmado no version.json da Mojang.
Runs 52773982179 e 52774592086 identificaram Tag anulável e dispatcher ausente. Desconsiderar assinaturas do Fabric 26.3. O job 163350310468 do run 52775333588 confirmou Commands.upstreamDispatcher no CraftServer alvo. [52776059629 / 163352746020](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52776059629/job/163352746020) compilou :nms:v26_R4:compileKotlin no commit 47dc7ed. Aguardando evidência N1. Na retomada compilar :bootstrap:bukkit:shadowJar, verificar hash e testar BetterHud isolado, incluindo registro de comandos e geração de recursos. Não considerar compilação como aprovação. O formato de dados 129 do alvo também deve ser considerado no N2 de Rituals.

### BetterHud 2.2.0 experimental — Paper 26.4.1 #93
[52779601530 / 163364809329](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52779601530/job/163364809329) compilou mas falhou em upstreamDispatcher.register por UnsupportedOperationException para integer(1, 2). O script compartilhado acionou também a matriz antiga 52779601452. Os três jobs entraram na etapa de fixture antes do cancelamento, sem evidência de quantos servidores iniciaram. Não aproveitar resultados. Commit 734169d restringiu a matriz ao disparo manual com trava comum e max-parallel 1.

[52780994500 / 163369581382](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52780994500/job/163369581382) commit e766dbf, fonte MIT 8f4b11dc4ffb30aeb4fb35632bb6ec1734546d76, SHA-256 0668ee8b020d933aaa40ed4f9e934167529830d7a8e33678ea54a0e1d951ef4f sem dependências obrigatórias declaradas. N1 experimental isolado aprovado. Registro pela API Paper LifecycleEvents.COMMANDS em vez do dispatcher interno. Evidência N2 parcial em duas partidas limpas com registro de betterhud, bh e hud e integridade ZIP de build.zip com pack.mcmeta e 836 entradas em assets em ambos os ciclos. Não comprova resposta da ajuda, reload a quente nem renderização. Próximo teste deve verificar saída efetiva, alteração persistente de configuração e reload, depois clientes Java e Bedrock. Não repetir N1 isolado sem mudança.

### BetterHud 2.2.0 — N2 experimental isolado
[52784928733 / 163383083252](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52784928733/job/163383083252), commit 4b2edfe, Paper 26.4.1 #93. Mesmo SHA-256 0668ee8b020d933aaa40ed4f9e934167529830d7a8e33678ea54a0e1d951ef4f da revisão experimental anterior, sem dependência obrigatória declarada. Dois ciclos limpos, dois retornos de ajuda por ciclo após betterhud help e bh help. Alterado apenas o destino sintético build-folder-location. hud reload confirmou sucesso em 1977 ms. O ZIP produzido no novo destino foi retirado antes da segunda partida. O servidor preservou a configuração e recriou o arquivo com pack.mcmeta e 836 entradas em assets. Integridade ZIP confirmada nos dois ciclos.

Aprovação limitada a comandos, recarregamento e persistência do pacote. N3 pendente de renderização em cliente Java e verificação da configuração Bedrock original. A fonte usa disable-to-bedrock-player com padrão true. Conferir o valor pré-atualização sem alterar comportamento para obter aprovação. Próxima fila independente: validar funções e conquista de Rituals no servidor com o datapack complementar e reconciliar lacunas do catálogo.

### Rituals 2.1.34 — inicialização sintética
Paper 26.4.1 #93, JAR intacto 8ad02d9e4cbf02e57dfb151d21aa0a70e609658f1fd786c37b84be559119c738 com o complemento de 52746718620, sem integrações opcionais. Os controles 52787619509/163392280953 e 52787891875/163393224336 falharam na colocação completa via console. Apenas a barreira inferior foi detectada. A escolha da altura e a criação da entidade dependem do placar de @p, ausente na sessão sem jogador. Não concluir defeito de gameplay a partir desse controle.

[52788200721 / 163394291501](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52788200721/job/163394291501), cafd416. N2 parcial. A função place_at_target criou a barreira inferior. O laboratório forneceu explicitamente uma entidade interaction marcada ec.fixture e executou initialize. Antes e depois da reinicialização, a entidade estava inicializada, tier 1 e ID positivo, com a barreira inferior. A macro warn_ritual_locked foi chamada e a referência à conquista place_totem resolveu durante o carregamento. Não houve jogador para receber aviso ou conquista. Preservar as falhas acima. N3 requer colocar totens alto e baixo por jogador, conferir consumo, colisão, aviso, conquista e persistência. Próxima etapa independente: conciliar o catálogo parcial com o inventário pré-Reino Gelado e identificar artefatos ausentes.

### Reconciliação por artefato no Paper 26.4.1 #93
[Índice de referência](EC-BASELINE.tsv) com 87 candidatos distintos do perfil de quarentena. 84 SHA-256 do job 163186876777, BKCommonLib do 163191158493 e MiniMOTD do 163196785428, total de 86 hashes. Vault 1.7.3 não executado por falta de digest oficial. Dependências incluem descritores e requisitos conhecidos do laboratório. Campos vazios significam informação ausente. O índice identifica entradas originais do laboratório, sem transferir resultados para hashes experimentais. Não representa inventário certificado do servidor anterior ao Reino Gelado.

A branch não fornece uma relação autoritativa dos 108 originais. Restam pelo menos 21 posições sem correspondência. PetHorses, Terra2.0, AeternumSeasons, AeternumCustomPortal, EtherFauna, ZioIA e GoldenPot são mencionados em documentos fora dos 87 e precisam de identificação e versões. Não somar automaticamente aliases, scripts ou dependências de teste. Para fechar a comparação usar manifesto sanitizado de nomes, versões e hashes pré-atualização, sem configurações ou dados reais.

[52790497639 / 163402165311](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52790497639/job/163402165311) N1 sem patch em grupo para ClickVillagers, CooperativeEndAccess, GSit, InvSeePlusPlus, JourneyMap e NameColor. Seis hashes idênticos ao índice, marcadores individuais, status local e encerramento limpo. N2 pendente por função, com jogador para interação, assentos, inventário, mapa e cor.

[52790790293 / 163403178807](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52790790293/job/163403178807) N1 sem patch no Paper 26.4.1 #93 para EssentialsX, EssentialsXChat e EssentialsXSpawn 2.22.1. Três hashes conferidos no índice, dependência Essentials resolvida, startup e parada limpa. Próximo N2: testar definição e persistência de spawn com consulta de configuração após reinício e validar formatação de chat com cliente. Não inferir integração com Vault.

### EssentialsXSpawn 2.22.1 — N2 sem patch
[52792987008 / 163410786013](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52792987008/job/163410786013), commit 2e32b01, Paper 26.4.1 #93. Os três SHA-256 coincidem com EC-BASELINE.tsv. EssentialsXSpawn depende de EssentialsX. Três partidas e paradas limpas, duas com verificador sintético. A API armazenou e recuperou dois pontos com mundo, coordenadas, yaw e pitch distintos, inclusive com letras maiúsculas na consulta do grupo. Grupo ausente retornou o padrão. Conferência independente das coordenadas no spawn.yml após cada parada instrumentada. Não cobre teleporte ou respawn com jogador. EssentialsXChat permanece N1, aguarda chat real.

### BreweryX 3.7.1 e BreweryXRecipes 1.1.0
[52793426752 / 163412285285](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52793426752/job/163412285285), commit 1eba9ae, Paper 26.4.1 #93. N1 sem patch para a dupla, SHA-256 iguais aos do EC-BASELINE.tsv. Dependência BreweryX resolvida, status Java e encerramento limpo. O bloqueio de obtenção do Vault no job 163149559886 permanece independente. Próximo N2 deve validar leitura de receita sintética, persistência após reinício e resultado de preparo. Economia e interação de jogadores seguem pendentes.

### BreweryX e BreweryXRecipes — N2 sintético sem patch

Paper 26.4.1 #93. BreweryX 3.7.1 SHA-256 c77e9cbb9cc57f06a8c2f46fefab9d907c00450c75db6dae3b6732a1e833371a e BreweryXRecipes 1.1.0 SHA-256 b880fde456bd7665778c54908e8397facf3768f3f80e49ecdd80dd52d9ea38d4, dependente de BreweryX. Mesmos hashes do controle N1.

- [52795705122 / 163420138847](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52795705122/job/163420138847) carregou ECProbeApple no recipes.yml descartável. A API criou o item com qualidade 8. O verificador serializou o item e, após reinício, recuperou nome e qualidade pelo BreweryX. O armazenamento dos bytes foi feito pelo verificador.
- [52796142081 / 163421630850](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52796142081/job/163421630850) confirmou também consulta via breweryrecipe e brewrp, busca sem distinção de maiúsculas, três maçãs, quatro minutos e retorno de receita inexistente via brewrecipe. Três partidas e paradas limpas em cada job.

Ainda faltam preparo em caldeirão, permissões de jogador e economia. Não inferir duração real pelo texto de ajuda. Próximo ciclo independente: conferir evidências de VeinMiner e VeinMinerEnchantment e testar o par com os hashes do índice se ainda faltar validação. Manter Vault na fila.

## VeinMiner e VeinMinerEnchantment 2.14.1 — Paper 26.4.1 #93

- N1 isolado sem patch, [52798290932 / 163428923491](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52798290932/job/163428923491). Modrinth SFHXVWPw e 8PcSaPJW, SHA-256 idênticos às respectivas linhas de EC-BASELINE.tsv. O segundo requer Veinminer. Consulta pelo log do job após HTTP 403 no download do ZIP.
- N2 parcial do complemento, [52798675595 / 163430212907](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52798675595/job/163430212907). Três partidas sequenciais. Paper aceitou veinminer_enchantment:veinminer na picareta de diamante e a chave apareceu nos dados do baú na escrita e após reinício sem reescrita. Persistência pelo mundo do Paper. Avisos de depreciação de Actions e setup-java pendentes de manutenção.
- Aguardando evidência de mineração em cadeia, permissões, drops e durabilidade com e sem encantamento em Java e Bedrock. Não repetir o teste do baú para os mesmos hashes. Próximo ciclo independente deve revisar a cobertura de Chunky e testar progresso e retomada de geração se pendentes. Vault continua na fila.

## Chunky 1.5.123 — Paper 26.4.1 #93

N2 isolado aprovado sem patch para geração, pausa e retomada manual. Modrinth OHR5NWjD, SHA-256 3666cb5fe003a977db0d4acc3519584d3a08f3ddb2d0dd9f92e99ca54e58dc3b, sem dependências obrigatórias de plugins.

- [52801076946 / 163438436137](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52801076946/job/163438436137) pausou e encerrou normalmente. O verificador ignorou a subpasta minecraft. Sem queda ou suspeito para quarentena.
- [52801393287 / 163439497895](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52801393287/job/163439497895) confirmou plugins/Chunky/tasks/minecraft/overworld.properties. Centro 8192,8192 e raio 1024. Primeira pausa em 749 chunks, SHA-256 ecb8a523530a9ecfd8e529668c7cac362aacebb07b7ae781243566f082f8bd21. Após reinício e chunky continue, segunda pausa em 1463, SHA-256 0e1a0e8b5021ad99a25971769c0c26a8d8a0ca6464ede1351795f16ff7b19030.

Não mede conclusão integral da região ou integração com geradores personalizados. Próximo ciclo deve conferir cobertura de InvSeePlusPlus e dependências antes de testar inventário sintético offline. Manter Vault na fila.

## InvSeePlusPlus 0.31.25 — Paper 26.4.1 #93

N2 isolado aprovado sem patch para gravação e leitura de inventário principal offline pela API. Modrinth VXT4oXVP, JAR principal, sem dependência obrigatória de outro plugin. SHA-256 57586cd39368cbb2b403592e9cc23edae7ca179c6827525f8a1a0eb424c42bc7.

[52804410623 / 163449857320](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52804410623/job/163449857320) confirmou slot de índice 4 inicialmente vazio para perfil sintético sem login. saveInventory retornou isSaved para sete esmeraldas. Após reinício, mainSpectatorInventory recuperou o mesmo item e quantidade sem nova escrita. O verificador guardou apenas a fase do teste.

Pendentes Ender Chest, interface, permissões e sincronização ao entrar em Java e Bedrock. Próximo ciclo pode testar Ender Chest com outro item e validar separação dos dois inventários. Manter Vault na fila.

## InvSeePlusPlus 0.31.25 — separação dos inventários offline

[52806314878 / 163456357077](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52806314878/job/163456357077), teste 2ca373e, Paper 26.4.1 #93. N2 isolado sem patch, mesmo SHA-256 57586cd39368cbb2b403592e9cc23edae7ca179c6827525f8a1a0eb424c42bc7. Um perfil sintético. Gravadas sete esmeraldas no índice 4 do inventário principal. Após reinício, índice 4 do Ender Chest vazio, gravados três diamantes. Após novo reinício, ambas as leituras pela API confirmaram tipo, quantidade e posição sem reescrever os itens. Interface, permissões e sincronização no login Java e Bedrock seguem pendentes.

Nova consulta a MilkBowl/Vault releases/latest devolveu 1.7.3 com digest nulo para Vault.jar. Manter pendência. Próximo ciclo deve comparar o build oficial atual de Geyser-Spigot com os hashes já testados antes de repetir qualquer teste da ponte.

## Ponte experimental com menus e skins — Paper 26.4.1 #93

Consulta oficial GeyserMC confirmou os mesmos SHA-256 do controle 52732088498 para Geyser #1359 e Floodgate #143. O bloqueio Brigadier oficial continua aberto. Não repetir esse controle sem alteração.

[52809021641 / 163465661669](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52809021641/job/163465661669), d30d883. Duas partidas sequenciais com status Java local e parada limpa, sete entradas sem dependências obrigatórias ausentes. Evidência N1 experimental limitada ao lote sem ViaVersion. Na segunda partida, BridgeProbe confirmou despacho de geyser help e sugestão help para geyser he pelo console. Nenhuma certificação de gameplay.

- Geyser 2.13.0-SNAPSHOT 1e292fe + Cloud PR175 0f0700e recompilado, SHA-256 a2321949135d1472eeca1634dbc8d93278172c3f2d0f393af965a21d0414dcaf. Hash distinto da compilação 52734477086. Nenhum JAR publicado.
- Floodgate #143 139e2cf7fbe5cc58f2533c1fc560395cbf1b7cd304667c6b19537e1486c628f1 e CraftEngine 26.12.2 ZxBpma2s cfe90c308173270a21868a00f09522b66a0351045e0e63edd864b80911a393cc.
- BetterModel 3.10.0-SNAPSHOT-566, BedrockGUI 2.0.12, BetterBedrockMenus 0.5.4 e BedrockSkinRestorer 2.0.0 com hashes e dependências de EC-BASELINE.tsv.

Próximo lote focado sugerido com CustomJukebox e JukeboxBedrock, conferindo antes evidências e dependências. Pendentes login, formulários, skins, modelos e sugestões no cliente Java/Bedrock, além da compatibilidade ViaVersion. O transporte configurado é NetherNet.

## CustomJukebox e extensão Bedrock 2.4.0 — Paper 26.4.1 #93

[52811704237 / 163474861045](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52811704237/job/163474861045) reproduziu falha de carga da extensão f1WuusR1 com CustomJukebox 3.7.1 sem ponte. EventRegistrar ausente apesar do softdepend Geyser-Spigot. Paper ficou pronto e parou normalmente. O seletor exige Geyser para este hash da extensão, sem modificar o JAR. Informar ao autor que o carregamento sem Geyser exige adiar o vínculo à API ou declarar dependência obrigatória.

[52812040081 / 163476003608](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52812040081/job/163476003608), b20716b, duas partidas por versão em sequência. N1 experimental e N2 parcial de integração. Em ambas as versões o log confirmou Geyser e Floodgate FOUND, entrega de CustomJukebox-Bedrock.mcpack ao Geyser, resposta de cjb-bedrock status e despacho e sugestão de ajuda Geyser. O teste automático verifica o cabeçalho de status e os comandos, a entrega foi conferida no log.

- CustomJukebox original EpWDkaHk 3.7.1 e extensão 2.4.0 com SHA-256 de EC-BASELINE.tsv. Atualização oficial gwm7xTBF 3.7.2 SHA-256 564b514efa54e7ac8e2d6ec4973ff30734347b667b14f75c9ee5996b4a2c5626, suporte declarado até 26.3. Manter original como referência.
- Geyser experimental 1e292fe + Cloud PR175 0f0700e SHA-256 f9d08e0b8f273a8e2c636a2e8f087cc277dfe3c180e0899c46934ae10d2740dc e Floodgate #143 139e2cf7fbe5cc58f2533c1fc560395cbf1b7cd304667c6b19537e1486c628f1.

Pendente validar recebimento no cliente, discos, volume e troca de mundo Java/Bedrock. Próximo ciclo deve revisar atualizações oficiais FAWE e EtherNMS e comparar com a falha isolada antes de novo teste. Preservar o bloqueio Brigadier oficial.

## FAWE EC-P022 e EtherNMS 0.1 — quatro chunks no Paper 26.4.1 #93

GitHub Releases e Modrinth continuam em FAWE 2.16.3 lmHhJ4ZF. Reutilizar a queda isolada anterior do oficial. O último erro de quarentena da extensão Jukebox já tem comparação com a ponte em 52812040081.

[52814548444 / 163484510179](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52814548444), de4bc03. N2 experimental isolado para edição e undo em memória. FAWE 2.16.4-SNAPSHOT EC-P022 SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4. Fonte EtherNms.java SHA-256 56f2dc6bda43db97ceccec9ae62fcfde5028955c86f2ead136dbf5f273b80542 incorporada somente ao verificador UndoProbe.

Cubo 8×8×8 em x e z de 12 a 19. INITIAL_512, GOLD_512 e AIR_512 confirmados. Bukkit conferiu o material nas 1536 leituras. EtherNMS validou CraftWorld.getHandle, BlockPos.asLong e of, ServerLevel.getBlockState e BlockState.isAir. A leitura NMS distingue ar de sólido neste cenário. O FAWE mantém o próprio adaptador. Não inferir integração dos demais consumidores ou desempenho em grandes volumes.

Próximo ciclo focado em biomas com restauração e controle de vizinhança. Fluidos e regeneração permanecem pendentes. Não repetir undo isolado com estes hashes sem alteração.

## FAWE EC-P022 — terreno bloqueado em N2

Paper 26.4.1 #93, FAWE experimental SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4. GitHub Releases ainda em 2.16.3. Preservar a evidência de undo de 512 blocos em separado.

- [52816189462 / 163535803643](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52816189462/job/163535803643) após falha de resolução PaperMC no job 163490084331. Bioma, fluxo e regeneração limitada falharam sem queda.
- [52830714614 / 163539450521](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52830714614/job/163539450521) confirmou fontes FAWE nível 0 com ar adjacente. Controles Bukkit no mesmo chunk fluíram com água nível 1 e lava nível 2. Na revisão 6ecb089 NEIGHBORS é OFF por padrão. Não atribuir ao patch sem comparar efeitos explícitos. BIOME=false, RESTORE=true não prova reversão. EditSession.regenerate retornou true mas após 100 ticks o alvo continuou ouro, vizinho de ferro intacto.
- [52831810128](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52831810128) d8fcd4a, jobs 163543162887 e 163543825487. HTTP 429 ao resolver Kotlin 2.4.21 antes de executar o Paper. Após normalização consultar jobs ativos e retomar apenas o job falho para observar chaves de biomas, efeitos de vizinhança explícitos e World.regenerate. Não repetir o controle padrão nem aprovar terreno com base no booleano. Se persistir limitação, avançar a fila independente de Gradle.

## FAWE EC-P022 — resultados parciais de terreno

Paper 26.4.1 #93, mesmo SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4 nas três execuções. Todos os jobs falharam na validação funcional, sem queda de servidor. Configurações alteradas somente em memória no processo sintético. Nenhum patch adicional no JAR.

- [52831810128 / 163553650189](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52831810128/job/163553650189) superou HTTP 429. NEIGHBORS explícito com fastMode(false) não bastou para os líquidos. World.regenerate restaurou bedrock e preservou o vizinho de ferro. Essa evidência não aprova EditSession.regenerate.
- [52835993383 / 163557354195](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52835993383/job/163557354195) e [52836905551 / 163560413001](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52836905551/job/163560413001) confirmaram N2 parcial experimental para fluxo com EXPERIMENTAL.ALLOW_TICK_FLUIDS ativado no verificador. Padrão false confirmado. Água nível 1 e lava nível 2 iguais aos controles Bukkit. Regeneração via mundo e limite passaram em ambos.
- Bloqueio de biomas persiste com sessão conjunta e separada. setBiome aceitou desert, Bukkit e FAWE leram deep_cold_ocean e snowy_plains respectivamente por execução. RESTORE divergente, sem prova de reversão. Não mudar configurações originais. Próximo diagnóstico deve comparar a paleta bruta da seção com leitura Bukkit, incluir controle de escrita Bukkit e verificar índices verticais no adaptador antes de patch. Preservar a falha de EditSession.regenerate em separado.

## FAWE EC-P023 — coordenadas de biomas no Paper 26.4.1 #93

[Controle EC-P022 52839648824 / 163569758885](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52839648824/job/163569758885), ed12e8f, SHA-256 ab63eb3bd78b593833e71fd178b8146e07957d0ec97ca89b4cd9b579e74c15a4. A leitura antiga do verificador também usava coordenadas reduzidas. Na seção 22 a entrada (1,3,1) permaneceu forest quando Bukkit escreveu desert em (6,14,6), mas virou desert ao editar pelo FAWE. O alvo Bukkit não recebeu desert. Sem queda.

[EC-P023 52840831481 / 163573760140](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52840831481/job/163573760140), 077bba6. FAWE 2.16.4-SNAPSHOT fonte 6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef, LICENSE.txt GPLv3, SHA-256 ae26d71db230f9d8ac2b02e5477917511b83e62949285cd3a9a5977302b85a82. GitHub Releases ainda em 2.16.3. Patch interno somente. Para o autor, adaptar leituras para coordenadas de bloco e expandir as 64 células da fila para 4096 entradas na seção, preservando entradas sem edição. Verificador corrigido para ler a coordenada local real.

N2 experimental parcial, nove verificações positivas. Bukkit e paleta confirmaram lukewarm_ocean → desert → lukewarm_ocean, com controle Bukkit prévio e vizinho x=10 preservado. Água e lava com ALLOW_TICK_FLUIDS ligado só no processo de teste. World.regenerate restaurou bedrock e manteve ferro vizinho. EditSession.regenerate segue pendente. Sem publicação de JAR.

Retomar com teste de bordas da célula, alturas negativas, biomas heterogêneos e persistência após reinício. Verificar o caminho de seção nova, undo e consumidores com o hash novo antes de reintegrar. Não transferir automaticamente aprovações EC-P022.

## EC-P023 — persistência de bioma e undo

[52842304005 / 163578778256](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52842304005/job/163578778256) a6517d1. Paper 26.4.1 #93, FAWE SHA-256 ae26d71db230f9d8ac2b02e5477917511b83e62949285cd3a9a5977302b85a82. N2 experimental isolado. Cinco partidas com parada limpa. UndoProbe e EtherNMS confirmaram ar, ouro e ar em 512 blocos. BiomeProbe verificou 4096 posições entre Y -32 e -17. Edição em (15,-17,15) alterou a célula de 64 posições de planície para deserto. As outras 4032 mantiveram floresta e savana alternadas. Após reinício a edição persistiu. Restauração explícita via setBiome confirmada em nova partida somente de leitura. Não cobre undo de bioma ou criação de seção ausente.

## EC-P023 — reintegração com WorldGuard

[52843395260 / 163582471038](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52843395260/job/163582471038) f4bf376. Paper 26.4.1 #93, FAWE ae26d71db230f9d8ac2b02e5477917511b83e62949285cd3a9a5977302b85a82, demais hashes idênticos a EC-BASELINE.tsv. Três partidas da dupla e uma do grupo, todas sequenciais com parada limpa.

- N2 experimental com WorldGuard 7.0.22. WRITE e PERSIST_RESTORE confirmaram bloco de ouro, persistência após reinício, restauração para ar, limites da região, flag BUILD DENY e remoção. Falta verificar proteção com jogador.
- N1 experimental no grupo ampliado com BetterStructures 2.7.19, FastAsyncVoxelSniper 3.3.0 e WorldEditSelectionViewer 1.5. Sem dependência ausente. Geração, pincéis e visualização no cliente seguem sem validação neste lote.

Próximo perfil skript no workflow fawe-target.yml para revalidar Skript-WorldEdit com EC-P023. Manter pendentes EditSession.regenerate, seção nova e testes integrados. Não repetir os perfis cells e regions com os mesmos hashes sem alteração.

## EC-P023 — Skript-WorldEdit

[52844613617 / 163586614529](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52844613617/job/163586614529) bacd588. N2 experimental isolado por console no Paper 26.4.1 #93. FAWE EC-P023 ae26d71db230f9d8ac2b02e5477917511b83e62949285cd3a9a5977302b85a82 como provedor de WorldEdit, Skript 2.17.2 compilado da revisão 72c7400 SHA-256 00ead975fb0f4f9a683922bd306c1fbc47b8fe97b841feeae6e13cbf429e6e0a e Skript-WorldEdit 1.1.6 oficial SHA-256 77075a7a7856db568aac8afed18151ee620b84824e5b9b7ae65bd7527dbf36bd. Últimos releases dos dois projetos Skript conferidos no GitHub. Seleção de quatro blocos, escrita de ouro, persistência após reinício, restauração explícita para ar e controle externo preservado. Duas paradas limpas. Não cobre seleção por jogador.

## EC-P023 — cinco dependentes reunidos

[52845786166 / 163590622070](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52845786166/job/163590622070) 429884b. Paper 26.4.1 #93. FAWE_PROFILE=skript e FAWE_CONSUMERS=all. Mesmos três SHA-256 do job 163586614529, mais WorldGuard 7.0.22, BetterStructures 2.7.19, FastAsyncVoxelSniper 3.3.0 e WorldEditSelectionViewer 1.5 com hashes de EC-BASELINE.tsv. Os cinco dependentes retidos na queda original iniciaram juntos. Sete entradas, nenhuma dependência ausente, duas partidas e paradas limpas.

N2 experimental para o cuboide do Skript-WorldEdit também neste lote. WRITE e RESTORE confirmados com quatro blocos e controle externo. Para os outros quatro consumidores, este job acrescenta somente inicialização conjunta. Permanecem as evidências isoladas anteriores. Não certifica gameplay ou o catálogo completo.

Próximo ciclo deve investigar EditSession.regenerate no EC-P023 comparando a implementação com World.regenerate e mantendo controle de borda. Ainda pendentes seção nova, consumidores com jogador, seleção visual, pincéis e estruturas. Não repetir o lote sem troca de hash ou cenário.

## EC-P024 — regeneração padrão via EditSession

Paper 26.4.1 #93, FAWE 2.16.4-SNAPSHOT fonte 6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef, LICENSE.txt GPLv3. GitHub Releases consultado, última versão 2.16.3. Teste interno sem distribuição de JAR.

- [Controle 52849574332 / 163603516178](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52849574332/job/163603516178) 05778f2, EC-P023 ae26d71db230f9d8ac2b02e5477917511b83e62949285cd3a9a5977302b85a82. EditSession.regenerate retornou true, mas após 100 ticks o alvo continuou GOLD_BLOCK. Controle IRON_BLOCK intacto. Falha funcional sem queda. Para o autor, EditSession incrementa changes e descarta o retorno de regenerateChunk delegado por PassthroughExtent. O valor interno não foi medido.
- [Correção 52850740503 / 163607455872](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52850740503/job/163607455872) 6f38bb5, EC-P024 dd881ca8d0fe74093571905003d1a886d270220b4ec3d687e4a9db068f06a570. N2 experimental parcial. Somente para BukkitWorld exato, sem biome ou seed explícitos, delegar a World.regenerate com a sessão como destino, esvaziar a fila e devolver o resultado do adaptador. Alvo BEDROCK e vizinho IRON_BLOCK após 100 ticks. Nove verificações positivas incluindo bioma, paleta, restauração e fluxos com ALLOW_TICK_FLUIDS no processo descartável.

Próximo ciclo testar undo da própria regeneração com histórico e seleção atravessando chunks, além de restrições de região. Revalidar perfis cells, regions e skript com hash novo antes de reintegrar. Sem extrapolar para wrappers, seed ou bioma explícitos, jogador ou produção.

## EC-P024 — histórico e limites em quatro chunks

[52851922944 / 163611439262](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52851922944/job/163611439262) 7254793. Paper 26.4.1 #93, FAWE dd881ca8d0fe74093571905003d1a886d270220b4ec3d687e4a9db068f06a570. N2 experimental isolado. EditSession.regenerate solicitou 16 blocos na base do mundo. allowedRegions limitou a operação aos quatro centrais em quatro chunks. Bedrock confirmada e undo nativo restaurou ouro. Doze posições restritas e vinte externas mantiveram ferro nas duas leituras. Controle de API sem jogador, sem inferir permissões de WorldGuard. Também passaram undo de 512 blocos com EtherNMS e WRITE, RESTORE e FINAL de biomas com 4096 posições em altura negativa. Cinco partidas e paradas limpas.

## EC-P024 — revalidação de dependentes

[52853095324 / 163615437440](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52853095324/job/163615437440) 5d3310d. Paper 26.4.1 #93. Mesmo FAWE dd881ca8d0fe74093571905003d1a886d270220b4ec3d687e4a9db068f06a570 nos grupos de 2, 5 e 7, seis partidas e paradas limpas em sequência. Outros seis hashes iguais aos do job 163590622070. Nenhuma dependência ausente.

N2 experimental na dupla WorldGuard 7.0.22 e FAWE para persistência da região, flag BUILD DENY, limites, remoção e restauração do bloco. N2 experimental no lote de sete para o cuboide de quatro blocos via Skript 2.17.2 e Skript-WorldEdit 1.1.6, persistência após reinício e restauração por console. BetterStructures 2.7.19, FastAsyncVoxelSniper 3.3.0 e WorldEditSelectionViewer 1.5 têm apenas inicialização conjunta N1 neste teste. Pendentes fiscalização de acesso com jogadores, estruturas, pincéis e seleção visual.

Não repetir cells, regions ou skript para este conjunto sem alteração. Próximo ciclo deve comparar builds oficiais e evidências de Skript e addons restantes, especialmente Particle, antes de reintegrar. Manter na fila FAWE em seção nova, parâmetros explícitos de regeneração e integração Java/Bedrock.

## Skript, Particle e YAML — Paper 26.4.1 #93

GitHub Releases consultado para Skript 2.17.2, sovdeeth/skript-particle v1.4.1 e Sashie/skript-yaml v1.7.2. Skript experimental 72c740067ca37fce2f975a3f3be0ebc182911660 com relocação legada bStats, SHA-256 4edb87e2d1654a669577aebc66895077e06798d6bc5398c32f5462937041e91a. Não confundir com a compilação usada com FAWE. Particle oficial Jh6dFJmx 61a82d608c496601c31ddd4874d0d97cf08487d5f26fee5b52b585789da6114d depende de Skript.

- [52856576121 / 163627260035](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52856576121/job/163627260035) N2 experimental parcial, círculo de raio 3 alterado para 7, valor numérico salvo em variável Skript e aplicado em novo círculo após reinício. Não comprova renderização. A comparação constante na linha 7 foi substituída por variável no teste seguinte.
- [52856954372 / 163628555876](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52856954372/job/163628555876) Particle passou com oito entradas, mas YAML registrou NoSuchMethodException duas vezes. Não aprovar o lote pelo status do job.
- [52857574531 / 163630655343](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52857574531/job/163630655343) controle isolado YAML 1.7.2 da715f2623db79e7d49ddbbf879fb1c0c04e4836e7836f4f1db27bad981d6e6a bloqueado. SkriptYaml usa o minor 4 de 26.4.1 e tenta representMapping com Boolean antigo. NullPointerException ao salvar vetor apesar do marcador em memória. Job vermelho preserva a falha. Revisão oficial ainda sem release e8b55043ec32c3d880cc18963f3a4009bf30879a usa major quando superior a 1. Compilação interna a1b77d6446da13e381a5173c75eab2f5f0b8d86c2e25c8792ad866466ced28e1 passou WRITE e READ.
- [52858219609 / 163632813889](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52858219609/job/163632813889) 0edcb3e, mesma revisão YAML recompilada ed05cff2ae7985d41bbfbd0463c0cb1444102101a76324cc35deb18c79a80e59. N2 experimental parcial para vetor YAML (2,3,5) e raio Particle após reinício. N1 no grupo para SkBee, LuckPerms, Skript-LuckPerms, Skript-Reflect e Skript-Variables, hashes individuais no log. Nenhum JAR publicado.

Próximo ciclo deve testar operações de Reflect e Variables com esses addons antes de combinar a variante de Skript com WorldEdit. Renderização, permissões de jogador e scripts reais pendentes. Preservar controle YAML e verificar nova release antes de selecionar versão para instalação.

## Reflect e Variables — persistência local no Paper 26.4.1 #93

Skript 2.17.2 experimental com bStats legado 4edb87e2d1654a669577aebc66895077e06798d6bc5398c32f5462937041e91a. Reflect oficial v2.6.3 0b422b828e17aac9e8417b6876924c1dcc221f6a065fb0a21b00da07fc298877. Variables oficial 1.2.4-beta Modrinth FyzHi2w3 dda4871d4bacee4cb513ef6149101645dc54f4e34c3b10583a98747d562349e8 requer Skript. Suporte declarado até 26.3. Preservar 1.1.1-beta no índice original.

- 52861076733 / 163642462052 e 52861560793 / 163644119739 falharam no comando sintético sem queda. Conversão Integer direta sem resultado com cast no segundo teste. Não atribuir causa ao addon sem isolar sintaxe.
- [52861994438 / 163645617690](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52861994438/job/163645617690) trio isolado. UUID.fromString e toString, escrita pelo SkriptVariableStore, leitura nativa, recuperação após reinício, atualização nativa, leitura pelo addon e exclusão conferidas.
- [52862527807 / 163647411249](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52862527807/job/163647411249) 9870d71. N2 experimental parcial no lote de oito. Alias ProbeInteger e parseInt seguidos de toHexString produziram ff para 255. Passaram também UUID, armazenamento, raio Particle e vetor YAML nas duas partidas. YAML e8b5504 recompilado 27ddec8899a8eb80532fd44735012d9404c4aad561c1cd5c258c8dfe8443badf. Demais hashes no log. Sem uso do editor web. Persistência fornecida pelo Skript, exclusão conferida em memória.

Próximo lote deve integrar esta variante do Skript e addons com FAWE EC-P024 e Skript-WorldEdit. Não misturar os hashes de Skript do perfil fawe-target e particle. Não inferir aprovação de scripts reais ou interface externa.

## Skript legado e FAWE EC-P024 — reintegração

[52865325314 / 163656970054](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52865325314/job/163656970054) 304b21a. Paper 26.4.1 #93, dez entradas e depois quatorze, sem dependências ausentes. Quatro partidas e paradas limpas. Dez descritores e hashes comuns idênticos nos dois lotes. [SHA-256 do lote](EC-52865325314.sha256) por nome lógico. Skript 2.17.2 legado, YAML e8b5504 recompilado, FAWE EC-P024, Skript-WorldEdit 1.1.6 e demais versões dos jobs 163647411249 e 163615437440.

N2 experimental parcial em ambos para Reflect, armazenamento local de Variables, vetor YAML, raio Particle e cuboide Skript-WorldEdit. Escrita e recuperação após reiniciar, quatro blocos restaurados e controle externo preservado. Os demais receberam verificações de inicialização. Sem certificar gameplay.

No lote maior WorldGuard 7.0.22 registrou aviso nas duas partidas. WorldGuardPlugin captura NoSuchMethodError em getWorldEdit().isFolia() e retorna false. Paper não é Folia. Manter aviso e revisar compatibilidade da API. FastAsyncVoxelSniper 3.3.0 registrou default-side ausente ou inválido na primeira partida apenas. SignOverwriteBrush carrega a propriedade e usa o padrão. Validar os dois lados de uma placa com jogador. Ambos eram os últimos builds consultados no Modrinth. O erro antigo de quarentena Jukebox tem controle posterior em 52812040081.

## BetterStructures 2.8.0 oficial — recarga isolada

[52866813750 / 163662019880](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52866813750/job/163662019880) e841678. Paper 26.4.1 #93. Modrinth Odb8cNql declara até 26.4, SHA-256 b184776889cdc0f8c100304000247fe5073fb23737db4af1d4925577bee82bb1. WorldEdit fornecido por FAWE EC-P024 dd881ca8d0fe74093571905003d1a886d270220b4ec3d687e4a9db068f06a570. Duas partidas e paradas limpas. N2 experimental parcial. Log confirmou Reloaded BetterStructures content após comando. SHA-256 do config.yml após recarga e após reinício 7073b600118e0175581a6ef2a361e1e682145e7ba0a24a6bcff484b1d30bc1dc. A versão 2.7.19 permanece no índice e no lote anterior.

Próximo ciclo deve testar geração de estrutura sintética e descarregamento controlado em mundo descartável antes de reintegrar 2.8.0. Manter avisos WorldGuard e VoxelSniper em revisão. Não repetir lote de 14 com os mesmos hashes e cenário.

## BetterStructures 2.8.0 — persistência em quatro chunks

[52869614235 / 163671461427](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52869614235/job/163671461427) 9c288b1. Mesmos SHA-256 de BetterStructures, EC-P024 e config.yml da recarga acima. Três partidas e paradas limpas. StructureProbe confirmou callback da fila, 16 blocos de ouro, 12 de vidro, quatro posições de barreira preservando ferro e diamante externo intacto. Mundo secundário salvo e descarregado após conclusão, reaberto após reinício, conferido e descarregado novamente. N2 experimental parcial. Geração natural e descarga durante operação pendente continuam sem evidência. Reintegrar apenas no lote de 14.

## Reintegração experimental de BetterStructures 2.8.0

[52870584131 / 163674761917](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52870584131/job/163674761917) 26ca6d6. Lote de 14, duas partidas sequenciais com status Java local e paradas limpas. Checks do lote passaram. O teste de estrutura ocorreu apenas em isolamento. WorldGuard voltou a avisar sobre detecção de Folia nas duas partidas e VoxelSniper sobre default-side duas vezes na primeira. Sem aprovação dos 108. Próximo passo é verificar a API isFolia no FAWE oficial frente ao WorldGuard e manter teste de placa com jogador na fila. Índice original preservado.

SHA-256 dos 14 JARs conforme descritores do job

    b184776889cdc0f8c100304000247fe5073fb23737db4af1d4925577bee82bb1  BetterStructures
    dd881ca8d0fe74093571905003d1a886d270220b4ec3d687e4a9db068f06a570  FAWE
    c357d873f41d6d34b454def64fadc8c0e7cbd6bb6561eda041962d5472a3f41d  FastAsyncVoxelSniper
    f559bad1effa0eaa00f44191d13512dcce962f271186043ed7ee1c10f39f36cf  LuckPerms
    68c0bc5a98478ffe16ad08e179bdf3825bbb4efcc4c68bfe81345e28b79ed4a2  SkBee
    4edb87e2d1654a669577aebc66895077e06798d6bc5398c32f5462937041e91a  Skript
    b92adef06c9737801f6e63f6e310840d6ba19e053e6966a94ca4478cc90e7aa9  Skript-LuckPerms
    61a82d608c496601c31ddd4874d0d97cf08487d5f26fee5b52b585789da6114d  Skript-Particle
    0b422b828e17aac9e8417b6876924c1dcc221f6a065fb0a21b00da07fc298877  Skript-Reflect
    dda4871d4bacee4cb513ef6149101645dc54f4e34c3b10583a98747d562349e8  Skript-Variables
    77075a7a7856db568aac8afed18151ee620b84824e5b9b7ae65bd7527dbf36bd  Skript-WorldEdit
    38c2db9f7ba03409e7a66181141bb8462ebec0b5522c9f879f53cdddce3c28e9  Skript-YAML
    abfa71a748cfbc25b61b60a053a931a9e3615c394395f07070431811261c9a5a  WorldEditSelectionViewer
    63cd44720f57312dc23bdeddab8996c4a9453f977ed7fece546fedb916e42291  WorldGuard

## WorldGuard 7.0.22 e FAWE — comparação de API

O aviso de 52870584131 ocorreu nas duas partidas com paradas limpas. Comparação estática do repositório oficial IntellectualSites/FastAsyncWorldEdit entre a base 6ecb089e5dcf3aab532c5a7411afd4df26b8b8ef e HEAD 21f892e8b1830119fa8072123964421629113083. Nenhuma das duas revisões declara isFolia nos arquivos abaixo. Os hashes são iguais entre revisões para cada fonte.

    64ce1545d92e37cb9f07ec13f6aa3f7e88857f8b325fb4870d504c3525cc062d  worldedit-bukkit/src/main/java/com/sk89q/worldedit/bukkit/WorldEditPlugin.java
    8ad0d23a90b8481307a107bfb5ca6bf7fd77948a5c3e07391faa590ce1d17eec  worldedit-core/src/main/java/com/sk89q/worldedit/WorldEdit.java

Sem indicação de correção por simples troca de revisão nesses fontes. Manter aviso, sem patch para silenciá-lo. Próximo teste focado deve conferir proteção de região com ações permitidas e negadas, persistência e limites com jogador. Manter prioridade da ponte oficial e integração Java/Bedrock.
