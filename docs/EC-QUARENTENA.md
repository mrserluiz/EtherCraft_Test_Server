# TestLab sequencial

Uma instância Paper 26.4.1 #93 por vez. Antes de disparar, conferir outros runs da branch. A trava de concorrência vale para este workflow. Manter as matrizes antigas paradas enquanto ele executa.

A primeira rodada usa o perfil público expanded-all-original-deps, Geyser e Floodgate. São 87 candidatos antes de verificar downloads, hashes e descritores. Faltam pelo menos 21 posições para o alvo de 108. Não inferir identidade com o servidor original. Os JARs verificados ficam temporariamente fora dos diretórios descartáveis do Paper.

## Retomada

1. Consultar o artefato triage e o log do job anterior. Preservar no registro operacional o run, job, hashes, versões, erros e próximas ações. Distinguir ausências de download, falhas de dependência, crashes e falhas de funcionalidade.
2. Em queda atribuível, retirar da próxima cópia apenas o suspeito e consumidores obrigatórios. Um crash ambíguo exige revisão do trecho fatal. Não escolher pela ordem de carregamento. O runner reproduz os suspeitos em sequência com dependências declaradas. Erros sem queda permanecem visíveis para tratamento individual.
3. Para uma correção, conferir release oficial e licença, alterar o pin do laboratório se justificado e incluir no mesmo commit o arquivo scripts/quarantine-focus.txt com uma linha como FAWE # tentativa 1 ou Skript,SkBee # tentativa 2. Usar os nomes do catálogo. A mudança desse arquivo na branch dispara o teste focado. O comentário diferencia tentativas. Adicionar integrações opcionais explicitamente. O modo focado busca apenas o grupo e dependências identificadas pelos descritores e índice anterior. Conferir provedores ausentes e aliases. Um reparo experimental exige preparação própria do artefato conforme a política.
4. Após testes individuais, reagrupar consumidores e executar N2 e N3. Uma linha apenas com # regressao final aciona o lote geral. Nunca usar o conjunto reduzido para aprovar produção.

O relatório de triagem fica sete dias no Actions. O código de saída sinaliza falha se a pilha geral estiver incompleta, mesmo que o processo reduzido encerre limpo. A automação de continuidade deve registrar os resultados persistentes na branch. Nenhuma configuração real, mundo ou JAR é publicado.

## Série de até dez testes

Alterar scripts/series.txt na branch compat-lab-20261228 dispara series.yml. Usar de 1 a 10 nomes distintos do catálogo, um por linha. Cada etapa executa um alvo e dependências em pasta descartável. O limite conta alvos. Um teste pode exigir vários reinícios sequenciais. Uma falha mantém o job vermelho e permite as próximas etapas. Consultar o resumo e series-triage por sete dias. Registrar hashes e resultados antes de trocar o lote. Para repetir apenas uma falha após correção usar quarantine-focus.txt em commit separado. Não disparar outros testes enquanto houver job do laboratório ativo. Preservar os fluxos específicos de integração e regressão final.
