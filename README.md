![Tabela Periódica em Python — elementos e massa molar](imagens/banner-tabela-periodica-python.png)

*Identidade Web Wild — lava + roxo, Montserrat Thin nos títulos.*

# Tabela Periódica em Python


Esse é o projeto que junta minhas duas áreas: estudo Engenharia de IA & Química e programo. Então fiz a ferramenta que eu mesmo queria ter na hora de estudar — buscar elemento e calcular massa molar de fórmula direto no terminal, sem abrir navegador e sem fazer conta na mão.

## Como usar

```bash
python3 tabela.py Fe                # busca por símbolo
python3 tabela.py ferro             # ...ou por nome (sem acento também vai)
python3 tabela.py 26                # ...ou por número atômico
python3 tabela.py formula H2O       # massa molar com a conta aberta
python3 tabela.py categoria halogênio
python3 tabela.py                   # modo interativo
```

```
$ python3 tabela.py formula Ca(OH)2
Ca(OH)2 — massa molar ≈ 74.092 g/mol
  Ca  Cálcio         1 ×   40.078 =    40.078 g/mol
  H   Hidrogênio     2 ×    1.008 =     2.016 g/mol
  O   Oxigênio       2 ×   15.999 =    31.998 g/mol
      TOTAL                            74.092 g/mol
```

A conta vem aberta, elemento por elemento, igual a gente faz no caderno. É de propósito: conferindo o passo a passo é que se aprende, e é assim que eu pego erro.

## O que sabe fazer

- Os 118 elementos: número atômico, símbolo, nome em português, massa atômica e categoria
- Busca por símbolo, nome (com ou sem acento) ou número
- Lista por família: `categoria metal-alcalino`, `categoria gás-nobre`...
- Massa molar de fórmula simples e nem tão simples:
  - `H2O`, `CO2`, `C6H12O6` (glicose)
  - Parênteses aninhados: `Ca(OH)2`, `Fe2(SO4)3`
  - Hidrato com ponto: `CuSO4.5H2O`
- Fórmula errada dá erro claro, não resultado errado disfarçado

As massas são os pesos atômicos padrão arredondados de sala de aula. Servem pra conta do dia a dia, não pra precisão de laboratório — deixo isso dito porque em química número sem contexto engana.

## Como funciona

Dois arquivos: `elementos.py` guarda os dados dos 118 elementos e `tabela.py` tem a busca, o parser da fórmula (pilha de contadores, o parêntese multiplica o grupo de dentro) e o terminal. Só biblioteca padrão.

Detalhe que importa: símbolo é sensível a maiúscula. `Co` é cobalto; `CO` é carbono + oxigênio. O parser respeita isso.

## Testes

```bash
python3 -m unittest -v
```

## Licença

MIT — pode usar, estudar e adaptar. Se for da química também, me conta o que achou.

---

[Walysson Lima](https://github.com/waissow) · Caxias/MA · Engenharia de IA & Química
