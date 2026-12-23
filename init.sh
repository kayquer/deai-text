#!/usr/bin/env bash
# Verificação da skill deai-text. Roda os casos de tests/casos/ contra
# skills/deai-text/ deste repo. Ver AGENTS.md para o fluxo de desenvolvimento.
#
#   ./init.sh                     todos os casos
#   ./init.sh caso-01             um caso (match por substring)
#   ./init.sh --cobertura         matriz de cobertura (não chama a API)
#   DEAI_MODELO=opus ./init.sh    outro modelo (default: sonnet)
#   DEAI_TENTATIVAS=1 ./init.sh   sem retry (para medir instabilidade)
set -euo pipefail
cd "$(dirname "$0")"

if python3 -V >/dev/null 2>&1; then
  python_cmd=(python3)
elif py -3 -V >/dev/null 2>&1; then
  python_cmd=(py -3)
else
  echo "falta: Python 3" >&2
  exit 1
fi
export PYTHONUTF8=1

if [[ "${1:-}" != --cobertura ]] && ! command -v claude >/dev/null; then
  echo "falta: claude (https://claude.com/claude-code)" >&2
  exit 1
fi

# Só na rodada completa. Durante o desenvolvimento de um caso, prompts/ ainda
# não precisa estar em dia — regenerar a cada iteração só suja o diff. Na
# rodada que serve de gate, um prompt avulso defasado é uma skill publicada
# diferente da testada, e isso ninguém percebe olhando o verde dos casos.
if [ $# -eq 0 ] && [ -f tools/build.py ]; then
  "${python_cmd[@]}" tools/build.py --verificar || exit 1
  "${python_cmd[@]}" tests/test_loop.py
fi

exec "${python_cmd[@]}" tests/verify.py "$@"
