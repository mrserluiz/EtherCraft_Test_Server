# Registro de homologação — EtherCraft TestLab

## 27/12/2026 — v0.1.1

Implementação testada: commit `3717d3d656dde2e2be6be70cf825ed7b006f6e4e`.

| Alvo | Canal da API | Hash SHA-256 | Java | Inicialização | Encerramento | Execução |
|---|---|---|---|---|---|---|
| Paper 26.4.1 #91 | BETA | Verificado | Temurin 25.0.5.1 | Done | Limpo (0) | [#1](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109162720) |
| Paper 26.3 #278 | STABLE | Verificado | Temurin 25.0.5.1 | Done | Limpo (0) | [#2](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109376979) |

- 26.4.1 #91 — SHA-256 oficial `c96f71504de828fc0faa5999668722d7b9c895959880eb29661a35916200ca8f`. [Relatório](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109162720/artifacts/17975699495)
- 26.3 #278 — SHA-256 oficial `4f241ca112ac83c862ef6ccb06fa9b6f89a2e65a3ca20d0d3e0ab90815683a80`. [Relatório](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109376979/artifacts/17976222315)
- Ambos os jobs concluíram com sucesso. Os artefatos foram verificados pela API GitHub; expiram em 03/01/2027.
- Foram enviados `version`, `list` e `stop` ao console local. A aprovação indica inicialização e encerramento limpo, não um teste funcional dos comandos ou de clientes.
- Os alertas do GitHub Actions indicam depreciação de Node 20 e das ações v4, especialmente setup-java@v4. Corrigir na futura revisão do pipeline; não impediram estes testes.

## Estado

- v0.1.1: **APROVADO** — ambiente isolado e smoke test do Paper.
- v0.2: pendente — carregamento de Geyser, Floodgate e ViaVersion com versões e hashes fixos, diagnósticos de plugin.
- Terra2, CraftEngine, BetterModel, AeternumSeasons, ZioIA e GoldenPot: não homologados.
- Login Java/Bedrock e compatibilidade de protocolo: não testados.
- Produção, mundos reais e dados de jogadores: não acessados nem alterados.

Nenhum resultado autoriza migração do servidor principal.
