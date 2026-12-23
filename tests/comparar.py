"""Reavalia respostas salvas e bloqueia regressões por caso."""
import json
import sys
from collections import Counter
from pathlib import Path

from loop_ai7 import CASES, digest, medir


def ler(arquivo):
    linhas = Path(arquivo).read_text(encoding="utf8").splitlines()
    meta, *dados = map(json.loads, linhas)
    texto = CASES.read_text(encoding="utf8")
    casos = {c["id"]: c for c in json.loads(texto)}
    if meta["casos"] != digest(texto) or meta["n"] < 1:
        raise ValueError("casos alterados ou amostra vazia")
    faltam = {(k, i) for k in casos for i in range(1, meta["n"] + 1)}
    acertos = Counter({k: 0 for k in casos})
    for d in dados:
        k = d["id"]
        if (k, d["rodada"]) not in faltam:
            raise ValueError("amostra duplicada ou desconhecida")
        faltam.remove((k, d["rodada"]))
        erros = medir(casos[k], d["resposta"])
        if erros != d["erros"] or "infra" in erros:
            raise ValueError(f"{k} com erro de infraestrutura ou avaliação divergente")
        acertos[k] += int(not erros)
    if faltam:
        raise ValueError("rodada incompleta")
    return meta, acertos


def comparar(base, nova, apenas_regressao=False):
    a, antes = ler(base)
    b, depois = ler(nova)
    if any(a[k] != b[k] for k in ("casos", "runner", "modelo", "n")):
        raise ValueError("configurações diferentes")
    n = a["n"]
    for k in antes:
        print(f"{k:16} {antes[k]}/{n} -> {depois[k]}/{n}")
    x, y = sum(antes.values()), sum(depois.values())
    print(f"Total {x} -> {y} de {n * len(antes)}")
    if antes - depois:
        print("Regressão em", ", ".join(antes - depois))
        return 1
    if y == x:
        print("Sem ganho medido")
        return 0 if apenas_regressao else 2
    print("Ganho observado sem regressão por caso")
    return 0


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("nova", type=Path)
    parser.add_argument("--sem-perda", action="store_true", help="aceita empate")
    args = parser.parse_args()
    try:
        sys.exit(comparar(args.base, args.nova, args.sem_perda))
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Comparação inválida. {exc}")
