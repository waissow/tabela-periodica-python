"""
Dados dos 118 elementos: número atômico, símbolo, nome (pt-BR),
massa atômica aproximada (u) e categoria.

As massas são os pesos atômicos padrão arredondados que a gente usa
na sala de aula — servem pra conta de massa molar do dia a dia,
não pra trabalho de precisão de laboratório.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Elemento:
    numero: int
    simbolo: str
    nome: str
    massa: float
    categoria: str


# numero, simbolo, nome, massa (u), categoria
_DADOS = """
1 H Hidrogênio 1.008 não-metal
2 He Hélio 4.003 gás-nobre
3 Li Lítio 6.94 metal-alcalino
4 Be Berílio 9.012 metal-alcalino-terroso
5 B Boro 10.81 metaloide
6 C Carbono 12.011 não-metal
7 N Nitrogênio 14.007 não-metal
8 O Oxigênio 15.999 não-metal
9 F Flúor 18.998 halogênio
10 Ne Neônio 20.180 gás-nobre
11 Na Sódio 22.990 metal-alcalino
12 Mg Magnésio 24.305 metal-alcalino-terroso
13 Al Alumínio 26.982 metal
14 Si Silício 28.085 metaloide
15 P Fósforo 30.974 não-metal
16 S Enxofre 32.06 não-metal
17 Cl Cloro 35.45 halogênio
18 Ar Argônio 39.948 gás-nobre
19 K Potássio 39.098 metal-alcalino
20 Ca Cálcio 40.078 metal-alcalino-terroso
21 Sc Escândio 44.956 metal-de-transição
22 Ti Titânio 47.867 metal-de-transição
23 V Vanádio 50.942 metal-de-transição
24 Cr Cromo 51.996 metal-de-transição
25 Mn Manganês 54.938 metal-de-transição
26 Fe Ferro 55.845 metal-de-transição
27 Co Cobalto 58.933 metal-de-transição
28 Ni Níquel 58.693 metal-de-transição
29 Cu Cobre 63.546 metal-de-transição
30 Zn Zinco 65.38 metal-de-transição
31 Ga Gálio 69.723 metal
32 Ge Germânio 72.630 metaloide
33 As Arsênio 74.922 metaloide
34 Se Selênio 78.971 não-metal
35 Br Bromo 79.904 halogênio
36 Kr Criptônio 83.798 gás-nobre
37 Rb Rubídio 85.468 metal-alcalino
38 Sr Estrôncio 87.62 metal-alcalino-terroso
39 Y Ítrio 88.906 metal-de-transição
40 Zr Zircônio 91.224 metal-de-transição
41 Nb Nióbio 92.906 metal-de-transição
42 Mo Molibdênio 95.95 metal-de-transição
43 Tc Tecnécio 98 metal-de-transição
44 Ru Rutênio 101.07 metal-de-transição
45 Rh Ródio 102.91 metal-de-transição
46 Pd Paládio 106.42 metal-de-transição
47 Ag Prata 107.87 metal-de-transição
48 Cd Cádmio 112.41 metal-de-transição
49 In Índio 114.82 metal
50 Sn Estanho 118.71 metal
51 Sb Antimônio 121.76 metaloide
52 Te Telúrio 127.60 metaloide
53 I Iodo 126.90 halogênio
54 Xe Xenônio 131.29 gás-nobre
55 Cs Césio 132.91 metal-alcalino
56 Ba Bário 137.33 metal-alcalino-terroso
57 La Lantânio 138.91 lantanídeo
58 Ce Cério 140.12 lantanídeo
59 Pr Praseodímio 140.91 lantanídeo
60 Nd Neodímio 144.24 lantanídeo
61 Pm Promécio 145 lantanídeo
62 Sm Samário 150.36 lantanídeo
63 Eu Európio 151.96 lantanídeo
64 Gd Gadolínio 157.25 lantanídeo
65 Tb Térbio 158.93 lantanídeo
66 Dy Disprósio 162.50 lantanídeo
67 Ho Hólmio 164.93 lantanídeo
68 Er Érbio 167.26 lantanídeo
69 Tm Túlio 168.93 lantanídeo
70 Yb Itérbio 173.05 lantanídeo
71 Lu Lutécio 174.97 lantanídeo
72 Hf Háfnio 178.49 metal-de-transição
73 Ta Tântalo 180.95 metal-de-transição
74 W Tungstênio 183.84 metal-de-transição
75 Re Rênio 186.21 metal-de-transição
76 Os Ósmio 190.23 metal-de-transição
77 Ir Irídio 192.22 metal-de-transição
78 Pt Platina 195.08 metal-de-transição
79 Au Ouro 196.97 metal-de-transição
80 Hg Mercúrio 200.59 metal-de-transição
81 Tl Tálio 204.38 metal
82 Pb Chumbo 207.2 metal
83 Bi Bismuto 208.98 metal
84 Po Polônio 209 metal
85 At Astato 210 halogênio
86 Rn Radônio 222 gás-nobre
87 Fr Frâncio 223 metal-alcalino
88 Ra Rádio 226 metal-alcalino-terroso
89 Ac Actínio 227 actinídeo
90 Th Tório 232.04 actinídeo
91 Pa Protactínio 231.04 actinídeo
92 U Urânio 238.03 actinídeo
93 Np Netúnio 237 actinídeo
94 Pu Plutônio 244 actinídeo
95 Am Amerício 243 actinídeo
96 Cm Cúrio 247 actinídeo
97 Bk Berquélio 247 actinídeo
98 Cf Califórnio 251 actinídeo
99 Es Einstênio 252 actinídeo
100 Fm Férmio 257 actinídeo
101 Md Mendelévio 258 actinídeo
102 No Nobélio 259 actinídeo
103 Lr Laurêncio 266 actinídeo
104 Rf Rutherfórdio 267 metal-de-transição
105 Db Dúbnio 268 metal-de-transição
106 Sg Seabórgio 269 metal-de-transição
107 Bh Bóhrio 270 metal-de-transição
108 Hs Hássio 277 metal-de-transição
109 Mt Meitnério 278 metal-de-transição
110 Ds Darmstádio 281 metal-de-transição
111 Rg Roentgênio 282 metal-de-transição
112 Cn Copernício 285 metal-de-transição
113 Nh Niônio 286 metal
114 Fl Fleróvio 289 metal
115 Mc Moscóvio 290 metal
116 Lv Livermório 293 metal
117 Ts Tenesso 294 halogênio
118 Og Oganessônio 294 gás-nobre
"""


def _carregar() -> list[Elemento]:
    elementos = []
    for linha in _DADOS.strip().splitlines():
        numero, simbolo, nome, massa, categoria = linha.split()
        elementos.append(
            Elemento(int(numero), simbolo, nome, float(massa), categoria)
        )
    return elementos


ELEMENTOS: list[Elemento] = _carregar()
POR_SIMBOLO: dict[str, Elemento] = {e.simbolo: e for e in ELEMENTOS}
POR_NUMERO: dict[int, Elemento] = {e.numero: e for e in ELEMENTOS}
