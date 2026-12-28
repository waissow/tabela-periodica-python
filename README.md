![Tabela Periódica em Python — Web Wild](banner-tabela-periodica-python.jpg)

# Tabela Periódica em Python

Eu estudo Engenharia de IA & Química e programo, então juntei as duas coisas: fiz a ferramenta que eu mesmo queria na hora de estudar. Busco elemento e calculo massa molar direto no terminal, sem abrir o navegador e sem fazer conta na mão.

No terminal ela segue a identidade da Web Wild: fundo escuro, lava amarelo/laranja nos títulos e destaques e um quadriculado discreto no cabeçalho do modo interativo. Se eu mando a saída pra pipe ou arquivo, ou defino `NO_COLOR=1`, ela sai em texto puro, sem cor nenhuma — do jeito que script e teste gostam.

## Como eu uso

```bash
python3 tabela.py Fe                  # busca por símbolo
python3 tabela.py ferro               # ou por nome, sem acento também vai
python3 tabela.py 26                  # ou por número atômico
python3 tabela.py formula Ca(OH)2     # massa molar com a conta aberta
python3 tabela.py formula CuSO4.5H2O  # hidrato também funciona
python3 tabela.py categoria halogênio # lista uma família
python3 tabela.py                     # modo interativo
```

Saída real:

```text
$ python3 tabela.py Fe
26 · Fe — Ferro
  massa atômica: 55.845 u
  categoria:     metal de transição

$ python3 tabela.py formula Ca(OH)2
Ca(OH)2 — massa molar ≈ 74.092 g/mol
  Ca  Cálcio         1 ×   40.078 =    40.078 g/mol
  H   Hidrogênio     2 ×    1.008 =     2.016 g/mol
  O   Oxigênio       2 ×   15.999 =    31.998 g/mol
      TOTAL                            74.092 g/mol
```

A conta vem aberta, elemento por elemento, igual eu faço no caderno. É de propósito: conferindo o passo a passo é que eu aprendo — e é assim que pego erro.

## O que ela sabe fazer

- Os 118 elementos: número atômico, símbolo, nome em português, massa atômica e categoria
- Busca por símbolo, nome (com ou sem acento) ou número
- Lista por família: `categoria metal-alcalino`, `categoria gás-nobre`...
- Massa molar com parênteses aninhados (`Ca(OH)2`, `Fe2(SO4)3`) e hidrato com ponto (`CuSO4.5H2O`)
- Fórmula errada dá erro claro, não resultado errado disfarçado

São dois arquivos só, biblioteca padrão e nada mais: `elementos.py` guarda os dados e `tabela.py` tem a busca, o parser da fórmula (pilha de contadores — o parêntese multiplica o grupo de dentro) e o terminal. Detalhe que eu faço questão: símbolo é sensível a maiúscula. `Co` é cobalto; `CO` é carbono + oxigênio.

As massas são os pesos atômicos padrão arredondados de sala de aula. Servem pra conta do dia a dia, não pra precisão de laboratório — em química, número sem contexto engana.

## Testes

```bash
python3 -m unittest
```

## Licença

MIT — pode usar, estudar e adaptar. Se você também é da química, me conta o que achou.

---

Walysson Lima · Caxias/MA · Engenharia de IA & Química
