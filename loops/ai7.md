# Ciclo de melhoria da AI-7

A regra trata de conectores de enchimento. A hipótese desta rodada era que distinguir uma ressalva de um simples acréscimo de informação evitaria que o modelo apagasse contrastes legítimos.

## Resultado observado

A versão de referência foi o commit `5fe58a6`. A candidata mudou as orientações nos catálogos de não ficção e de português. As duas receberam as [mesmas entradas](../tests/ai7.json) e o mesmo pedido de auditoria do runner. O Claude CLI executou três chamadas por entrada e versão com o alias `sonnet`, sem retentativas.

| Casos | Antes | Depois |
|---|---:|---:|
| Citações em ata e depoimento | 6/6 | 6/6 |
| Contraste entre prazo e preço do frete | 2/3 | 3/3 |
| Contraste sobre backups | 3/3 | 3/3 |
| Conectores dispensáveis em dois avisos | 6/6 | 6/6 |
| Economia no trem e perda da balsa | 2/3 | 3/3 |
| Leitos disponíveis após vistoria | 2/3 | 3/3 |
| Total | 21/24 | 24/24 |

A suíte geral passou em 25/25 casos com `DEAI_TENTATIVAS=1`. Os oito textos foram criados para o teste. As [respostas arquivadas](../tests/historico/ai7/) são saídas reais. A primeira linha de cada JSONL registra o modelo, o número de repetições e os hashes da skill, dos casos e do código de execução. O alias pode mudar de versão ao longo do tempo.

Cada resposta precisa das quatro seções. A tabela da primeira deve citar AI-7 nos dois casos de enchimento e omitir o ID nos demais. A segunda deve preservar as expressões de `manter` e eliminar as de `retirar`. Uma falha em qualquer critério reprova a resposta. O comparador rejeita amostras incompletas, erros de infraestrutura e configurações divergentes. Uma queda por caso reprova a comparação mesmo com ganho no total.

A amostra é pequena e foi usada para orientar a correção. Ela mede esses critérios específicos. Por exemplo, em `deposition`, rodada 1 da candidata, o modelo incluiu uma nota editorial na reescrita e usou português na análise de um texto em inglês. A resposta passou no teste de conectores. A qualidade geral, a seleção automática da skill e outros modelos exigem avaliações próprias.

## Reproduzir a avaliação sem usar API

Na raiz, use Python 3. No Windows, `py -3` também funciona.

```bash
python3 tests/test_loop.py
python3 tests/comparar.py tests/historico/ai7/base.jsonl tests/historico/ai7/candidata.jsonl
```

## Iniciar uma nova rodada

1. Escolha uma falha observada. Se os casos já atingiram o teto, crie um conjunto novo e separado antes de medir a base. Preserve o conjunto histórico.
2. Rode a base antes de editar a skill. Cada execução com o padrão de três repetições consome 24 chamadas ao Claude CLI. Use nomes inéditos para os arquivos.
3. Leia os erros e altere uma regra. Mantenha casos, avaliador, modelo e número de repetições fixos.
4. Rode a candidata e compare. O código de saída é 0 para ganho sem perda, 2 para empate e 1 para queda ou comparação inválida. Use `--sem-perda` para aceitar empate em uma verificação de regressão.
5. Revise as respostas e execute a suíte geral. Se houver perda, investigue antes de aceitar a alteração. Pare quando não houver ganho ou quando todos os casos passarem. Guarde também as falhas.

```bash
python3 tests/loop_ai7.py antes
# Edite a regra e gere o prompt completo.
python3 tools/build.py
python3 tests/loop_ai7.py depois
python3 tests/comparar.py tests/results/antes.jsonl tests/results/depois.jsonl
DEAI_TENTATIVAS=1 ./init.sh
```

Para comparar uma execução nova com o último resultado aprovado, use o arquivo histórico como referência.

```bash
python3 tests/comparar.py tests/historico/ai7/candidata.jsonl tests/results/depois.jsonl --sem-perda
```

A suíte geral executa os testes locais do avaliador e os casos de regressão. As novas chamadas do experimento de 24 respostas são opcionais e separadas.
