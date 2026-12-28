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

Visual Web Wild no terminal (fundo escuro, lava amarelo/laranja e
quadriculado discreto no cabeçalho) só quando a saída é um terminal
de verdade. Com NO_COLOR definido, ou mandando a saída pra pipe/
arquivo/teste, sai texto puro, sem nenhum código ANSI.
"""

from __future__ import annotations

import os
import re
import sys
import unicodedata
from collections import Counter

from elementos import ELEMENTOS, POR_NUMERO, POR_SIMBOLO, Elemento

# ---------------------------------------------------------------------------
# Design system Web Wild no terminal
#
# Mesmos tokens do site: fundo quase preto (#050505), texto #f5f5f7,
# muted #a8a8b8 e lava #ff5e00 -> #ffb300 -> #ffe600 nos títulos e
# destaques. Um acento por vez; o resto é preto e cinza.
#
# Cor só em TTY: pipe, arquivo e teste recebem texto puro, e a
# presença de NO_COLOR (qualquer valor) desliga tudo, como manda
# a convenção https://no-color.org
# ---------------------------------------------------------------------------

_FUNDO = (5, 5, 5)  # --ww-bg #050505
_TEXTO = (245, 245, 247)  # --ww-text #f5f5f7
_MUTED = (168, 168, 184)  # --ww-muted #a8a8b8
_FAINT = (143, 143, 158)  # --ww-faint #8f8f9e
_LAVA = ((255, 94, 0), (255, 179, 0), (255, 230, 0))  # #ff5e00 #ffb300 #ffe600
_LAVA_SUAVE = (255, 210, 122)  # --ww-lava-soft #ffd27a
_PERIGO = (255, 138, 138)  # --ww-danger #ff8a8a
_RESET = "\033[0m"


def _usar_cor() -> bool:
    """True só com terminal de verdade e sem NO_COLOR."""
    if "NO_COLOR" in os.environ or os.environ.get("TERM") == "dumb":
        return False
    return bool(getattr(sys.stdout, "isatty", lambda: False)())


def _pintar(texto: str, cor: tuple[int, int, int], *, negrito: bool = False) -> str:
    """Texto na cor dada sobre o fundo escuro; puro se cor desligada."""
    if not _usar_cor():
        return texto
    peso = "1;" if negrito else ""
    r, g, b = cor
    fr, fg, fb = _FUNDO
    return f"\033[{peso}38;2;{r};{g};{b};48;2;{fr};{fg};{fb}m{texto}{_RESET}"


def _lava(texto: str, *, negrito: bool = True) -> str:
    """Gradiente lava caractere a caractere, igual ao do site."""
    if not _usar_cor():
        return texto
    visiveis = [i for i, c in enumerate(texto) if c != " "]
    if not visiveis:
        return _pintar(texto, _LAVA[1], negrito=negrito)
    partes = []
    for i, c in enumerate(texto):
        if c == " ":
            partes.append(_pintar(c, _TEXTO))
            continue
        pos = visiveis.index(i) / max(len(visiveis) - 1, 1)  # 0..1
        trecho = min(int(pos * (len(_LAVA) - 1)), len(_LAVA) - 2)
        fracao = pos * (len(_LAVA) - 1) - trecho
        cor = tuple(
            round(a + (b - a) * fracao)
            for a, b in zip(_LAVA[trecho], _LAVA[trecho + 1])
        )
        partes.append(_pintar(c, cor, negrito=negrito))  # type: ignore[arg-type]
    return "".join(partes)


def _cabecalho() -> str:
    """Quadriculado discreto em caracteres + título lava + assinatura."""
    grade_a = "  + · + · + · + · + · + · + · + · + · + · + · +"
    grade_b = "  · + · + · + · + · + · + · + · + · + · + · + ·"
    return "\n".join(
        [
            _pintar(grade_a, _FAINT),
            _pintar(grade_b, _FAINT),
            f"  {_lava('Tabela Periódica')}  {_pintar('· Web Wild', _MUTED)}",
            _pintar("  118 elementos e massa molar, direto no terminal.", _MUTED),
            _pintar(grade_b, _FAINT),
            _pintar(grade_a, _FAINT),
            _pintar("  Digite 'ajuda' pra ver os comandos, ou 'sair'.", _MUTED),
        ]
    )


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
        # Pinta depois de alinhar, pra ANSI não bagunçar as colunas.
        linhas.append(
            f"  {_pintar(f'{simbolo:<3}', _LAVA_SUAVE, negrito=True)} "
            f"{elemento.nome:<12} {qtd:>3} × "
            f"{elemento.massa:>8.3f} = {parcial:>9.3f} g/mol"
        )
    rotulo_total = f"{'TOTAL':<12}"
    valor_total = f"{total:>9.3f}"
    linhas.append(
        f"  {'':<3} {_lava(rotulo_total)} {'':>3}   {'':>8}   "
        f"{_pintar(valor_total, _LAVA[1], negrito=True)} g/mol"
    )
    return "\n".join(linhas)


def mostrar(elemento: Elemento) -> str:
    if not _usar_cor():
        return (
            f"{elemento.numero} · {elemento.simbolo} — {elemento.nome}\n"
            f"  massa atômica: {elemento.massa} u\n"
            f"  categoria:     {elemento.categoria.replace('-', ' ')}"
        )
    return (
        f"{_pintar(str(elemento.numero), _MUTED)} "
        f"{_pintar('·', _MUTED)} {_lava(elemento.simbolo)} "
        f"{_pintar('—', _MUTED)} {_pintar(elemento.nome, _TEXTO, negrito=True)}\n"
        f"  {_pintar('massa atômica:', _MUTED)} "
        f"{_pintar(str(elemento.massa), _LAVA_SUAVE, negrito=True)} "
        f"{_pintar('u', _MUTED)}\n"
        f"  {_pintar('categoria:    ', _MUTED)} "
        f"{_pintar(elemento.categoria.replace('-', ' '), _TEXTO)}"
    )


_AJUDA = """\
Digite um símbolo (Fe), nome (ferro), número (26) ou:
  formula H2O          massa molar com a conta aberta
  categoria halogênio  lista os elementos da família
  sair"""


def _ajuda() -> str:
    if not _usar_cor():
        return _AJUDA
    return "\n".join(
        [
            _pintar("Digite um símbolo (Fe), nome (ferro), número (26) ou:", _MUTED),
            f"  {_pintar('formula H2O', _LAVA_SUAVE, negrito=True)}"
            f"{_pintar('          massa molar com a conta aberta', _MUTED)}",
            f"  {_pintar('categoria halogênio', _LAVA_SUAVE, negrito=True)}"
            f"{_pintar('  lista os elementos da família', _MUTED)}",
            f"  {_pintar('sair', _LAVA_SUAVE, negrito=True)}",
        ]
    )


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
        print(_ajuda())
    elif verbo in {"formula", "massa"}:
        if not resto:
            print(_pintar("Uso: formula H2O", _MUTED))
        else:
            try:
                valor = f"{massa_molar(resto):.3f}"
                if _usar_cor():
                    print(
                        f"{_lava(resto)} {_pintar('— massa molar ≈', _MUTED)} "
                        f"{_pintar(valor, _LAVA[1], negrito=True)} "
                        f"{_pintar('g/mol', _MUTED)}"
                    )
                else:
                    print(f"{resto} — massa molar ≈ {valor} g/mol")
                print(detalhar_formula(resto))
            except ValueError as exc:
                print(_pintar(f"Erro: {exc}", _PERIGO))
    elif verbo == "categoria":
        achados = por_categoria(resto)
        if not achados:
            print(_pintar(f"Nenhum elemento na categoria {resto!r}.", _PERIGO))
        for elemento in achados:
            numero = f"{elemento.numero:>3}"
            simbolo = f"{elemento.simbolo:<3}"
            print(
                f"  {_pintar(numero, _MUTED)} "
                f"{_pintar(simbolo, _LAVA_SUAVE, negrito=True)} {elemento.nome}"
            )
    else:
        elemento = buscar(comando.strip())
        if elemento:
            print(mostrar(elemento))
        else:
            print(
                _pintar(
                    f"Não achei {comando.strip()!r}. Tenta 'ajuda'.", _PERIGO
                )
            )
    return True


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        executar(" ".join(argv[1:]))
        return 0
    print(_cabecalho())
    while True:
        try:
            linha = input(_pintar(">>> ", _LAVA[1], negrito=True))
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not executar(linha):
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
