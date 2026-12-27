# Retomada do EtherCraft TestLab — v0.1.1 (27/12/2026)

## Objetivo imediato
Restabelecer um laboratório Linux efêmero de homologação, sem tocar na EnxadaHost, no EtherCraft principal, em seu banco de dados ou em seus mundos.

## Diagnóstico inicial
O workflow original estava ativo, mas a API do GitHub não retornava nenhuma execução registrada. O script não aceitava o domínio atual `fill-data.papermc.io` e usava o agente de usuário genérico do curl. A existência de uma falha anterior de execução não foi comprovada.

## Seleção do teste
- Candidato: Paper 26.4.1 #91, Java 25.
- Controle: Paper 26.3 #278, Java 25.
- Metadados e hash: obtidos diretamente do serviço oficial PaperMC v3 no runner.
- Portas: servidor Java vinculado somente a 127.0.0.1, sem túnel, RCON ou query.
- Tempo: 12 minutos por job; até 300 segundos de inicialização e 60 de encerramento.
- Artefatos: relatório, console e metadados Paper (sete dias); não publicar JAR, mundos ou segredos.

## Fases de homologação
1. Confirmar inicialização e encerramento limpo do Paper isolado nas duas builds.
2. Instalar versões fixas e verificadas de Geyser, Floodgate e ViaVersion; verificar carregamento, dependências e mensagens de incompatibilidade.
3. Adicionar Terra2, CraftEngine/BetterModel e AeternumSeasons em cenários descartáveis.
4. Testar plugins próprios (ZioIA, GoldenPot e outros) com dados e contas exclusivamente de laboratório, nunca credenciais de produção.
5. Testar conexões Java/Bedrock com clientes de teste e verificar os resultados; a simples inicialização dos plugins não conta como homologação de protocolo.

Nenhuma etapa autoriza migração da produção. Backup integral, restauração testada, validação em cópia isolada e autorização explícita são condições para migrar.

## Referências
- https://docs.papermc.io/misc/downloads-service/
- https://docs.papermc.io/paper/getting-started/
- https://github.com/mrserluiz/EtherCraft_Test_Server/actions
