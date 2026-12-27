# TestLab v0.2 — sessão interativa de homologação

## Escopo aprovado em 27/12/2026

Ambos os clientes, Java e Bedrock, em uma máquina efêmera GitHub Actions, exclusivamente para testar software do EtherCraft. O runner público do GitHub não é um servidor de jogo permanente. A sessão manual permite 12 ou 30 minutos de homologação após a inicialização do túnel, selecionáveis no workflow; o job inteiro tem teto de 43 minutos. A janela de 30 min foi solicitada pelo proprietário em 27/12/2026. Sem reinício automático, sem mundo de produção, sem RCON, sem SSH e sem portas administrativas públicas.

## Versões candidatas fixadas
- Paper 26.4.1 #91 (hash previamente verificado)
- Geyser-Spigot 2.13.0-SNAPSHOT #1358
- Floodgate-Spigot 2.2.5-SNAPSHOT #143
- Playit Agent 2.1.1 (imagem oficial fixada por digest)
- Java 25

As duas builds GeyserMC são selecionadas pelo número e versão e têm seus hashes conferidos pela API de downloads oficial. ViaVersion e demais plugins permanecem fora deste primeiro teste: Paper e Geyser precisam aceitar o mesmo protocolo Java 26.4.1.

## Primeiro valide o modo smoke

Actions → [EtherCraft TestLab — Crossplay QA](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/workflows/crossplay.yml) → Run workflow → smoke. Este modo não usa segredos nem abre túneis. O smoke local também roda após alterações de código do pipeline em `main`; a sessão interativa permanece exclusivamente manual. Verifique a inicialização dos plugins, listeners TCP Java 25565 e sinalização NetherNet 19132, e encerramento limpo. Este teste NÃO comprova UDP/WebRTC, sinalização externa, login ou jogabilidade. A execução [52111418889](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52111418889) confirmou os listeners TCP, mas não havia UDP fixo em 19132; o critério de smoke anterior falhou por essa razão. Um aviso de inicialização do Brigadier também merece teste de sugestões de comandos no cliente.

## Configure o Playit (somente conta do proprietário)

1. Entre em https://playit.gg/ e crie um agente dedicado e exclusivo do TestLab, não reutilize o agente de produção.
2. Crie um túnel Minecraft Java com destino local 127.0.0.1:25565; registre o endereço atribuído.
3. Crie o túnel do tipo **Minecraft Bedrock (NetherNet)** (não o preset Bedrock antigo), no mesmo agente. Em Configuration help → Geyser, copie as configurações completas oferecidas por Playit. O preset NetherNet exige sinalização específica; não basta um túnel UDP.
4. Configure os quatro Repository Secrets no [GitHub do TestLab](https://github.com/mrserluiz/EtherCraft_Test_Server/settings/secrets/actions):
   - PLAYIT_AGENT_SECRET: chave do agente dedicado.
   - TESTLAB_NETHERNET_CONFIG: trecho YAML do botão Copy da ajuda de configuração Geyser (contém token privado).
   - TESTLAB_JAVA_PLAYER: nick Java exato (conta oficial).
   - TESTLAB_BEDROCK_PLAYER: gamertag Xbox exato, sem o prefixo Floodgate.
5. **Nunca** copie as chaves ou o trecho YAML no chat, issues, commits, inputs de Actions ou logs. Nenhuma cobrança ou plano premium é necessário antes de verificar as opções disponíveis na conta.

## Sessão

Actions → Crossplay QA → Run workflow → session (branch main) → session_minutes: 12 ou 30 (padrão: 30).

O laboratório inicia mundo novo, modo criativo e pacífico, com online-mode e whitelist obrigatórios. Geyser usa Floodgate e mantém o prefixo padrão. O agente Playit só inicia depois de a whitelist conter exatamente os dois perfis autenticados. Caso a consulta de um perfil não funcione, o workflow falha fechado. Nenhuma autenticação é desativada e nenhum operador é criado.

O console e o mundo da sessão interativa não são publicados; apenas o resumo não sensível. O runner encerra servidor e agente no prazo. Os endereços atribuídos pelo Playit podem ser reutilizados enquanto os respectivos túneis existirem e permanecerem válidos na conta. O endereço fica offline enquanto o runner estiver desligado. Nenhuma confirmação de login é inferida até o usuário conectar.

## Referências oficiais
- https://playit.gg/support/use-geyser-with-playit/
- https://geysermc.org/wiki/floodgate/features/
- https://geysermc.org/wiki/api/downloads.geysermc.org/build-specific/
- https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features

## Primeira sessão de conexão

- Agente dedicado criado, separado do agente antigo. As duas rotas gratuitas foram reservadas no painel Playit (não publicamos os nomes nem credenciais aqui). O túnel Bedrock NetherNet para Geyser atualmente é experimental e pode mudar.
- [Registro do agente](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52114336327): sucesso; sem Minecraft ou portas publicadas.
- [Primeira tentativa](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52114882816): Paper, Geyser e Floodgate iniciaram e dois perfis autenticados foram incluídos na whitelist. Os dois túneis apareceram online, mas não houve confirmação de registro da sinalização externa do Geyser no prazo; a sessão foi encerrada automaticamente. Nenhum login foi presumido.
- Ajuste: a lista de candidatos WebRTC é colocada em `bedrock.signaling.advertise-addresses`, conforme o esquema Geyser v11+. Se NXS não registrar na primeira inicialização, o servidor é reiniciado com o agente já iniciado, após persistir e verificar os dois perfis da whitelist. O Java continua testável durante a janela de QA mesmo se NXS não registrar. Relatórios indicam apenas categorias de diagnóstico e presença de login, sem divulgar valores sensíveis.
- Execuções interativas iniciadas pelo operador em commits únicos para homologação; os workflows efêmeros são removidos após iniciar. O modo regular `session` continua manual.

## Homologação Windows — 27/12/2026

- [Sessão de 30 minutos](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52118977208): **login Java confirmado** por evento de entrada no mundo com perfil autorizado. Cliente Bedrock Windows GDK 1.26.71 retornou Terracotta / InitialConnection-149 enquanto a sessão estava ativa. Playit apresentou ambos os túneis online, mas o Geyser não confirmou registro NXS. O relatório antigo encontrou IllegalArgumentException no console geral, sem comprovar qual componente originou a exceção.
- A consulta à API oficial confirmou Geyser #1358 como último build disponível em 27/12/2026. A configuração privada do painel Playit não mudou. O modo NetherNet experimental do Playit informa que seus endereços podem variar, embora tenham permanecido iguais nestes testes.
- Próxima revisão diagnóstica: os candidatos ICE manuais opcionais fornecidos pelo painel (ignorados pela sinalização Playit) foram omitidos para isolar o registro NXS. Habilitado diagnóstico NetherNet apenas nas sessões interativas; o relatório exporta somente categorias fixas e nomes de classes/métodos sem parâmetros. A mudança não prova resolução do Bedrock até nova sessão e login autenticado. A sessão aberta não é interrompida por esse commit.
