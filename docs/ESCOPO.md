# EtherCraft TestLab — Escopo de criação (v0.1)

Data: 2026-12-15. Origem: decisão do usuário nesta conversa.

## Objetivo
Reativar o antigo EtherCraft_Test_Server como laboratório temporário e controlado para validar Paper 26.4 Alpha e plugins do EtherCraft, sem hospedar um servidor público jogável e sem modificar o servidor de produção da EnxadaHost.

## Decisões
- Usar o repositório existente e GitHub Actions com runner Linux efêmero.
- Execução manual, com duração limitada, logs e relatório como artefatos.
- Não usar mundos reais, credenciais, arquivos privados ou backup da produção nos testes.
- Não expor porta pública, VPN ou túnel na primeira fase; o IP antigo 109.90.x.x não identifica a tecnologia utilizada.
- Backup de produção 26.3 informado pelo usuário em 15/12/2026; restauração ainda não validada. Não abrir mundos originais na 26.4.
- Integração com ChatGPT via repositório, leitura de logs e resultados; não pressupor acesso remoto à VM.
- A instalação da Alpha na produção dependerá de validação e autorização explícita.

## Fases
1. **v0.1**: pipeline manual; Paper 26.4 fornecido por URL oficial e checksum; inicialização isolada; verificação de log; relatório e upload de artefatos.
2. **v0.2**: matriz de versões e plugins, instalação segura de artefatos de teste, verificações de inicialização, dependências e exceções.
3. **v0.3**: cenários YAML e controlador de testes para comandos, APIs e geração de mundos descartáveis.
4. **v0.4**: testes de protocolo Java/Bedrock com clientes de teste e Geyser/Floodgate, somente após viabilidade técnica e autorização.

## Critérios de aceite v0.1
- Workflow pode ser acionado manualmente com URL HTTPS de download PaperMC e SHA-256.
- Runner encerra o processo no prazo; nenhuma porta é exposta ao público.
- O job falha quando Paper não inicializa ou há erros graves no log.
- Logs e relatório são preservados em artefatos; não há dados de produção.
- O resultado distingue sucesso de inicialização de compatibilidade funcional dos plugins (não testada).

## Pendências
- Verificar link oficial e hash da build 26.4 Alpha escolhida.
- Confirmar versão Java exigida pela build e adaptar o runner se necessário.
- Implementar testes reais para Terra2, CraftEngine, AeternumSeasons, Geyser, Floodgate e addons; não afirmar compatibilidade sem executar.
- Verificar política e cotas atuais do GitHub Actions; não usar como hospedagem persistente.
- Verificar causa histórica da parada: repositório atual tinha apenas README e nenhum workflow recuperável.

## Segurança
- Nunca publicar token, senha, IP de administração, whitelist, backup ou arquivos de mundo.
- Plugins de terceiros só de fontes verificadas e sob licença adequada.
- Ambiente isolado e descartável; dados de teste não retornam à produção.

## Atualização v0.1.1 — 27/12/2026
O escopo original é mantido como referência histórica. A seleção manual de URL/hash da fase v0.1 foi substituída por versão e build exatas, com URL e SHA-256 resolvidos na API oficial PaperMC. Veja [RETOMADA.md](RETOMADA.md). Nenhuma alteração de produção foi autorizada.
