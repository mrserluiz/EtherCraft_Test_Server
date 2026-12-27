# EtherCraft TestLab 👑

Laboratório **temporário, isolado e automatizado** para testes do Paper Minecraft e, futuramente, dos plugins do EtherCraft.

**Não é hospedagem de servidor jogável.** Não executa testes nos mundos de produção.

## Estado
- v0.1.1: retomada do smoke test, com seleção de build, consulta automática ao serviço oficial PaperMC v3, verificação SHA-256 e encerramento validado.
- Alvo inicial: Paper 26.4.1 #91 (Beta confirmado pela API oficial), Java 25. **Smoke test aprovado em 27/12/2026.**
- Controle de comparação: Paper 26.3 #278 (estável). **Smoke test aprovado em 27/12/2026.**
- Resultados confirmados pelos logs de Actions: [26.4.1 #91](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109162720) e [26.3 #278](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/runs/52109376979). O smoke test não comprova compatibilidade com plugins ou clientes. [Registro de homologação](docs/RESULTADOS.md).

## Uso
1. Abra [Actions → EtherCraft TestLab — Paper smoke test](https://github.com/mrserluiz/EtherCraft_Test_Server/actions/workflows/testlab.yml) → Run workflow.
2. Informe a versão Minecraft e o número exato da build (padrão 26.4.1 / 91).
3. Consulte o resultado do job e o artefato `ethercraft-testlab-report`.
4. Para comparar com a produção, rode novamente com versão 26.3 / build 278, sem usar os arquivos de produção.

O laboratório busca a URL, o canal e o SHA-256 publicados pela API oficial. Uma build inexistente ou falha de verificação interrompe o teste.

**Atenção:** não coloque tokens, senhas, mundos ou plugins privados no repositório.

## Documentação
[Escopo, fases, segurança e critérios de aceite](docs/ESCOPO.md). Veja também [a retomada v0.1.1](docs/RETOMADA.md).

O GitHub Actions é usado apenas para testes curtos e controlados, sujeito aos limites e políticas da plataforma.
