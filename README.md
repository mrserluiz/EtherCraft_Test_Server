# EtherCraft TestLab 👑

Laboratório **temporário, isolado e automatizado** para testes do Paper Minecraft e, futuramente, dos plugins do EtherCraft.

**Não é hospedagem de servidor jogável.** Não executa testes nos mundos de produção.

## Estado
- v0.1: infraestrutura inicial do smoke test no GitHub Actions.
- Nenhuma execução validada ainda. Não equivale a suporte comprovado a Paper 26.4, Geyser ou plugins.

## Uso
1. Abra **Actions → EtherCraft TestLab — Paper smoke test → Run workflow**.
2. Informe uma URL HTTPS **oficial** do arquivo PaperMC `.jar` e o **SHA-256 publicado/verificado** da mesma build.
3. Consulte o resultado do job e baixe o artefato `ethercraft-testlab-report`.
4. Se a build exigir outra versão de Java, ajuste a configuração do workflow antes de testar.

**Atenção:** não coloque tokens, senhas, mundos ou plugins privados nos campos de entrada.

## Documentação
[Escopo, fases, segurança e critérios de aceite](docs/ESCOPO.md).

O GitHub Actions é usado apenas para testes curtos e controlados, sujeito aos limites e políticas da plataforma.
