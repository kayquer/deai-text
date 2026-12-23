"""Experimento AI-7. Cada chamada conta, inclusive a primeira falha."""
import argparse
import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import verify

ROOT = Path(__file__).resolve().parent
CASES = ROOT / "ai7.json"


def medir(caso, resposta):
    if not resposta or not resposta.strip():
        return ["infra"]
    partes = re.split(r"(?m)^#{1,4}\s*([1-4])[.)][^\n]*\n", resposta)
    if partes[1::2] != list("1234") or not partes[4].strip():
        return ["formato"]
    auditoria, texto = partes[2], partes[4].casefold()
    erros = []
    marcou = any(re.search(r"\bAI-7\b", linha) for linha in auditoria.splitlines()
                 if linha.lstrip().startswith("|"))
    if marcou != bool(caso["retirar"]):
        erros.append("faltou AI-7" if not marcou else "falso positivo AI-7")
    erros.extend("perdeu " + t for t in caso["manter"] if t.casefold() not in texto)
    erros.extend("sobrou " + t for t in caso["retirar"] if t.casefold() in texto)
    return erros


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def executar(destino, n):
    dados = CASES.read_text(encoding="utf8")
    casos = json.loads(dados)
    skill = verify.carregar_skill()
    if n < 1 or not casos or len({c["id"] for c in casos}) != len(casos):
        raise ValueError("confira repetições e IDs")
    for c in casos:
        if not c["manter"] or any(t not in c["entrada"] for t in c["manter"] + c["retirar"]):
            raise ValueError(c["id"])
    pasta = ROOT / "results"
    pasta.mkdir(exist_ok=True)
    arquivo = pasta / (destino + ".jsonl")
    meta = dict(modelo=verify.MODELO, skill=digest(skill), casos=digest(dados),
                runner=digest(Path(__file__).read_text(encoding="utf8") +
                              Path(verify.__file__).read_text(encoding="utf8")), n=n)

    def chamada(par):
        i, caso = par
        saida = verify.rodar(skill, dict(caso, genero="nao-ficcao"))
        return dict(id=caso["id"], rodada=i, erros=medir(caso, saida), resposta=saida)

    with arquivo.open("x", encoding="utf8") as f, ThreadPoolExecutor(3) as pool:
        print(json.dumps(meta), file=f, flush=True)
        tarefas = [(i, c) for i in range(1, n + 1) for c in casos]
        for item in pool.map(chamada, tarefas):
            print(json.dumps(item, ensure_ascii=False), file=f, flush=True)
            print(item["rodada"], item["id"], item["erros"] or "OK", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("nome", type=lambda s: re.fullmatch(r"[a-zA-Z0-9_-]+", s)[0])
    parser.add_argument("-n", type=int, default=3)
    args = parser.parse_args()
    executar(args.nome, args.n)
