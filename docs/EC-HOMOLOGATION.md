# EC-Homologation — política permanente do TestLab

## Níveis
- N1: inicialização, identificação de versão, ausência de erros críticos, encerramento limpo.
- N2: funcionalidade sintética, integridade e persistência conforme responsabilidade do plugin.
- N3: integração e gameplay Java/Bedrock quando aplicável.
- N4: liberação controlada, backup e plano de reversão em produção.

## Regras
Cada plugin deve possuir identificação, versão/hash, versão/build Paper, nível, estado, dependências, evidência (run/job), bloqueio e próxima ação. Estados: aprovado sem patch, aprovado experimental, bloqueado, aguardando evidência. Não confundir download, enable marker ou cobertura com aprovação. N2 isolado permite avançar outros plugins; N3/N4 não são implícitos. Reutilizar evidência para a mesma combinação de artefatos; revalidar alterações e dependentes. Testar em paralelo por grupos, depois integração. Não publicar JAR modificado de terceiros, dados reais ou credenciais. Produção somente após autorização.

## Registro inicial — 29/12/2026
Catálogo informado: 108. Levantamento anterior de 59 aprovados e 49 restantes é preliminar e não reconciliado com evidências individuais; não usar como contagem certificada.

| Componente | Nível/estado | Evidência |
|---|---|---|
| InventoryRollbackPlus 1.8.6 experimental | N2 isolado, N3 pendente | [52531904681](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52531904681), [52553538202](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52553538202) |
| Geyser oficial | bloqueado, Brigadier | [52553538202](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52553538202) |
| Geyser Cloud experimental | bloqueado, desabilitado no startup | [52553538202](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52553538202) |
| Floodgate | integração pendente | mesmo run |
| CraftEngine | N1 isolado | [52409308979](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52409308979) |
| BKCommonLib e TrainCarts | N1 experimental | mesmo run |
| Skript e complementos sem Particle | N1 experimental | mesmo run |
| Skript + Particle, relocação legada | N1 experimental | [52409897475](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52409897475) |

## Fila
1. Geyser: identificar causa de desativação do build experimental.
2. Reconciliar os 108 plugins com logs individuais, sem inferir aprovação de jobs mistos.
3. Validar FAWE, BetterHud, PetHorses e demais bloqueios.
4. Projetos próprios: Terra2.0, AeternumSeasons, AeternumCustomPortal, EtherFauna, ZioIA e scripts.
5. Integração geral e N4. Expansão Reino Gelado fora do escopo atual.
