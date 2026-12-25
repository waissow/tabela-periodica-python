#!/usr/bin/env python3
"""
Tabela periódica no terminal — química + Python.

Eu estudo Engenharia de IA & Química, então esse projeto junta as duas
coisas: buscar elemento e calcular massa molar de fórmula sem abrir
o navegador nem fazer conta na mão.

Uso:
    python3 tabela.py Fe              # busca por símbolo
    python3 tabela.py ferro           # ...ou por nome (sem acento também vai)
    python3 tabela.py 26              # ...ou por número atômico
    python3 tabela.py formula H2O     # massa molar da água
    python3 tabela.py formula Ca(OH)2
    python3 tabela.py formula CuSO4.5H2O   # hidrato também funciona
    python3 tabela.py categoria halogênio  # lista uma família
    python3 tabela.py                 # modo interativo
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter

from elementos import ELEMENTOS, POR_NUMERO, POR_SIMBOLO, Elemento


def _sem_acento(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    ).lower()


def buscar(termo: str) -> Elemento | None:
    """Acha um elemento por símbolo, número atômico ou nome."""
    termo = termo.strip()
    if termo.isdigit():
        return POR_NUMERO.get(int(termo))
    # Símbolo é sensível a maiúscula: Co é cobalto, CO seria carbono+oxigênio.
    if termo in POR_SIMBOLO:
        return POR_SIMBOLO[termo]
    alvo = _sem_acento(termo)
    for elemento in ELEMENTOS:
        if _sem_acento(elemento.nome) == alvo:
            return elemento
    return None


def por_categoria(categoria: str) -> list[Elemento]:
    alvo = _sem_acento(categoria)
    return [e for e in ELEMENTOS if _sem_acento(e.categoria) == alvo]


# ---------------------------------------------------------------------------
# Massa molar
#
# Parser da fórmula com pilha de contadores:
#   H2O        -> H:2, O:1
#   Ca(OH)2    -> o parêntese multiplica o que está dentro
#   Fe2(SO4)3  -> aninha quantas vezes precisar
#   CuSO4.5H2O -> o ponto separa o hidrato (5 águas grudadas)
# ---------------------------------------------------------------------------

_TOKEN_FORMULA = re.compile(r"[A-Z][a-z]?|\d+|[().]")


def contar_atomos(formula: str) -> Counter:
    """Conta quantos átomos de cada elemento tem na fórmula."""
    tokens = _TOKEN_FORMULA.findall(formula)
    if "".join(tokens) != formula.replace(" ", ""):
        raise ValueError(f"Fórmula inválida: {formula!r}")

    pilha: list[Counter] = [Counter()]
    multiplicador_hidrato = 1  # depois do ".", o número multiplica o resto
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "(":
            pilha.append(Counter())
        elif tok == ")":
            if len(pilha) == 1:
                raise ValueError("Parêntese fechando sem abrir")
            grupo = pilha.pop()
            vezes = 1
            if i + 1 < len(tokens) and tokens[i + 1].isdigit():
                vezes = int(tokens[i + 1])
                i += 1
            for simbolo, qtd in grupo.items():
                pilha[-1][simbolo] += qtd * vezes
        elif tok == ".":
            # Hidrato: o número seguinte multiplica tudo que vem depois.
            if i + 1 < len(tokens) and tokens[i + 1].isdigit():
                multiplicador_hidrato = int(tokens[i + 1])
                i += 1
            else:
                multiplicador_hidrato = 1
            pilha.append(Counter())
            # Fecha esse grupo no fim, já multiplicando (ver abaixo).
            pilha[-1]["__hidrato__"] = multiplicador_hidrato
        elif tok.isdigit():
            raise ValueError(f"Número solto na fórmula: {tok}")
        else:  # símbolo de elemento
            if tok not in POR_SIMBOLO:
                raise ValueError(f"Elemento desconhecido: {tok}")
            vezes = 1
            if i + 1 < len(tokens) and tokens[i + 1].isdigit():
                vezes = int(tokens[i + 1])
                i += 1
            pilha[-1][tok] += vezes
        i += 1

    # Fecha grupos de hidrato que ficaram abertos.
    while len(pilha) > 1:
        grupo = pilha.pop()
        vezes = grupo.pop("__hidrato__", None)
        if vezes is None:
            raise ValueError("Parêntese aberto sem fechar")
        for simbolo, qtd in grupo.items():
            pilha[-1][simbolo] += qtd * vezes
    if not pilha[0]:
        raise ValueError("Fórmula vazia")
    return pilha[0]


def massa_molar(formula: str) -> float:
    """Massa molar em g/mol (aproximada, com as massas da tabela)."""
    return sum(
        POR_SIMBOLO[simbolo].massa * qtd
        for simbolo, qtd in contar_atomos(formula).items()
    )


def detalhar_formula(formula: str) -> str:
    """Mostra a conta aberta, elemento por elemento — igual no caderno."""
    linhas = []
    total = 0.0
    for simbolo, qtd in sorted(contar_atomos(formula).items()):
        elemento = POR_SIMBOLO[simbolo]
        parcial = elemento.massa * qtd
        total += parcial
        linhas.append(
            f"  {simbolo:<3} {elemento.nome:<12} {qtd:>3} × "
            f"{elemento.massa:>8.3f} = {parcial:>9.3f} g/mol"
        )
    linhas.append(f"  {'':<3} {'TOTAL':<12} {'':>3}   {'':>8}   {total:>9.3f} g/mol")
    return "\n".join(linhas)


def mostrar(elemento: Elemento) -> str:
    return (
        f"{elemento.numero} · {elemento.simbolo} — {elemento.nome}\n"
        f"  massa atômica: {elemento.massa} u\n"
        f"  categoria:     {elemento.categoria.replace('-', ' ')}"
    )


_AJUDA = """\
Digite um símbolo (Fe), nome (ferro), número (26) ou:
  formula H2O          massa molar com a conta aberta
  categoria halogênio  lista os elementos da família
  sair"""


def executar(comando: str) -> bool:
    """Roda um comando; devolve False quando é pra sair."""
    partes = comando.strip().split(maxsplit=1)
    if not partes:
        return True
    verbo = _sem_acento(partes[0])
    resto = partes[1] if len(partes) > 1 else ""

    if verbo in {"sair", "exit", "quit"}:
        return False
    if verbo == "ajuda":
        print(_AJUDA)
    elif verbo in {"formula", "massa"}:
        if not resto:
            print("Uso: formula H2O")
        else:
            try:
                print(f"{resto} — massa molar ≈ {massa_molar(resto):.3f} g/mol")
                print(detalhar_formula(resto))
            except ValueError as exc:
                print(f"Erro: {exc}")
    elif verbo == "categoria":
        achados = por_categoria(resto)
        if not achados:
            print(f"Nenhum elemento na categoria {resto!r}.")
        for elemento in achados:
            print(f"  {elemento.numero:>3} {elemento.simbolo:<3} {elemento.nome}")
    else:
        elemento = buscar(comando.strip())
        print(mostrar(elemento) if elemento else f"Não achei {comando.strip()!r}. Tenta 'ajuda'.")
    return True


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        executar(" ".join(argv[1:]))
        return 0
    print("Tabela periódica — digite 'ajuda' ou 'sair'.")
    while True:
        try:
            linha = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not executar(linha):
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
