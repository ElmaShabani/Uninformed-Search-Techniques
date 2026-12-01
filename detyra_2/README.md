# Detyra 2 – Inteligjencë Artificiale

**03/12/2026**

Kërkim i informuar me A*, formulim SAT, programim me kufizime dhe kërkim lokal metaheuristik. Kodi përdor bibliotekën standarde të Python 3.10+.

Nga rrënja e projektit:

```bash
python3 detyra_2/blocked_queens.py
python3 detyra_2/seating_sat.py --output /tmp/seating.cnf
python3 detyra_2/killer_sudoku.py
```
## 1. Blocked N‑Queens me A*

Duhet të vendosim nga një mbretëreshë në secilin rresht të tabelës $N \times N$, pa përdorur qelizat e bllokuara dhe pa ndarë një kolonë ose diagonale. Programi lexon faktet `num(i).` dhe `block(r,c).` me indekse prej 1 dhe jep faktet `queen(r,c).`. [Përshkrimi dhe instanca e KU Leuven](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)

Gjendja $s=(c_1,\ldots,c_k)$ përmban kolonat e mbretëreshave në $k$ rreshtat e parë. Veprimi shton një mbretëreshë të vlefshme në rreshtin vijues me kosto 1. A* zgjeron gjendjen me $f(s)=g(s)+h(s)$ më të vogël, ku $g(s)=k$. Në barazim, përparësi ka thellësia më e madhe, pastaj rendi i futjes. Gjendja është qëllim kur $k=N$.

Le të jetë $D_r(s)$ bashkësia e kolonave të vlefshme në rreshtin e mbetur $r$, pas kontrollit të katrorëve të bllokuar dhe sulmeve nga mbretëreshat e vendosura.

| Heuristika | $h(s)$ |
| --- | --- |
| `zero` | $0$. Jep një bazë krahasimi me kosto uniforme. |
| `remaining` | $N-k$, numri i vendosjeve të mbetura. |
| `forward` | $+\infty$ kur ndonjë $D_r(s)$ është bosh. Përndryshe $N-k$. |
| `matching` | $+\infty$ kur grafi bipartit rresht–kolonë me brinjë $(r,c)$ për $c\in D_r(s)$ nuk ka matching që mbulon çdo rresht të mbetur. Përndryshe $N-k$. |

### Heuristika e pranueshme e propozuar

Propozojmë `matching` si zgjerim të tri heuristikave të para. Nga `remaining` ruajmë kufirin $N-k$, ndërsa nga `forward` ruajmë kontrollin e kolonave të lejuara. Kontrolli shtesë kërkon kolona të ndryshme për të gjithë rreshtat e mbetur njëkohësisht. Ky kusht përdor të njëjtën ide të kardinalitetit si modeli SAT në pjesën 2. Çdo rresht i mbetur merr saktësisht një kolonë të lejuar dhe çdo kolonë pranon më së shumti një mbretëreshë. Relaksimi heq vetëm konfliktet diagonale **ndërmjet mbretëreshave ende të pavendosura**. Kënaqshmëria e formulës së relaksuar është ekuivalente me ekzistencën e një matching-u që mbulon rreshtat.

Çdo plotësim i vlefshëm i gjendjes përmbush edhe formulën e relaksuar. Prandaj, nëse matching-u dështon, gjendja nuk ka rrugë deri te qëllimi dhe kostoja e saj e mbetur është $+\infty$. Kur matching-u ekziston, $N-k$ është kufi i poshtëm sepse çdo hap vendos vetëm një mbretëreshë. Kështu $h(s)\le h^*(s)$ në të dy rastet. Në gjendjet e plotësueshme, $g+h=N$, ndaj përfitimi i `matching` vjen nga prerja e gjendjeve të pamundura. Shpenzimi shtesë i matching-ut mund të rrisë kohën edhe kur zgjerohen më pak nyje.

| Instanca | `zero` | `remaining` | `forward` | `matching` | Rezultati |
| --- | ---: | ---: | ---: | ---: | --- |
| KU Leuven 4×4 | 10 | 7 | 6 | 5 | SAT |
| Shembulli 8×8 | 1410 | 85 | 48 | 36 | SAT |
| Dy rreshta me vetëm të njëjtën kolonë | 2 | 2 | 1 | 0 | UNSAT |

Tabela numëron gjendjet e zgjeruara, pa numëruar qëllimin. `matching` zgjeron më pak gjendje se secila prej tri heuristikave bazë në të tre rastet. Krahasuar me `forward`, numri bie nga 6 në 5 në tabelën 4×4 dhe nga 48 në 36 në tabelën 8×8. Në rastin e fundit, të dy rreshtat kanë domain jo bosh, por bashkë kanë vetëm një kolonë. `matching` e zbulon pamundësinë që në rrënjë.

```bash
python3 detyra_2/blocked_queens.py instanca.lp --heuristic matching
```

## 2. Formula SAT për 100 mysafirët

Le të jenë $I=\{1,\ldots,100\}$ mysafirët, $T=\{1,\ldots,10\}$ tavolinat dhe $F,M$ dy grupet e gjinisë të dhëna në hyrje. $x_{it}$ është e vërtetë kur mysafiri $i$ ulet në tavolinën $t$. Le të jenë $A$ çiftet që kërkojnë tavolina të ndryshme dhe $B$ çiftet që kërkojnë të njëjtën tavolinë. Formula është konjunksioni i klauzolave të mëposhtme dhe i enkodimeve CNF të kufijve të kardinalitetit.

| Kufizimi | Formula |
| --- | --- |
| Së paku një tavolinë për $i$ | $\bigvee_{t\in T} x_{it}$ për çdo $i$ |
| Së shumti një tavolinë për $i$ | $\neg x_{it}\lor \neg x_{iu}$ për çdo $i$ dhe $t<u$ |
| Kapaciteti i tavolinës | $\sum_{i\in I} x_{it}\le10$ për çdo $t$ |
| Çiftet e ndara | $\neg x_{it}\lor \neg x_{jt}$ për çdo $(i,j)\in A$ dhe çdo $t$ |
| Çiftet bashkë | $(\neg x_{it}\lor x_{jt})\land(x_{it}\lor \neg x_{jt})$ për çdo $(i,j)\in B$ dhe çdo $t$ |
| Ekuilibri gjinor | $\sum_{i\in F}x_{it}\le 6$ dhe $\sum_{i\in M}x_{it}\le 6$ për çdo $t$ |

Të 100 mysafirët ulen dhe kapaciteti total është 100, ndaj kufijtë e sipërm detyrojnë që çdo tavolinë të ketë saktësisht 10 veta. Nëse $f$ është numri i grave në një tavolinë, diferenca është $|f-(10-f)|=|2f-10|$. Me numra të plotë, kushti $|2f-10|\le3$ jep $f\in\{4,5,6\}$. Kjo është ekuivalente me kufirin 6 për secilën gjini.

### Shndërrimi në CNF

Për çdo kufi $\operatorname{AtMost}(k,z_1,\ldots,z_m)$, përdoren variablat ndihmëse $S_{i,j}$, të cilat tregojnë se të paktën $j$ nga $z_1,\ldots,z_i$ janë të vërteta. Mjafton $j\le k+1$. Vendosim $S_{i,0}=\top$, $S_{i,j}=\bot$ për $j>i$, dhe përdorim:

```text
S[i,j]  ↔  S[i−1,j] ∨ (S[i−1,j−1] ∧ z[i])
¬S[m,k+1]
```

Nëse $y=S_{i,j}$, $a=S_{i-1,j}$, $b=S_{i-1,j-1}$ dhe $z=z_i$, ekuivalenca jep katër klauzola. Konstantet thjeshtohen gjatë gjenerimit:

```text
(¬a ∨ y) ∧ (¬b ∨ ¬z ∨ y) ∧ (¬y ∨ a ∨ b) ∧ (¬y ∨ a ∨ z)
```

Ekuivalencat detyrojnë çdo numërues të përfaqësojë pikërisht numrin e zgjedhjeve deri në prag. Çdo ulje e vlefshme zgjerohet me vlerat e numëruesve në një model SAT, dhe projeksioni i çdo modeli SAT te variablat $x$ jep një ulje të vlefshme. Numëruesi ka $O(m(k+1))$ variabla dhe klauzola.

Skedari `data/seating.json` përmban lista demonstrimi dhe një vendosje shembull. Gjeneratori verifikon dëshminë kundrejt të gjitha **70 630 klauzolave** të instancës me **18 030 variabla**, përfshirë 1 000 variablat e uljes. Për lista të tjera, fusha `witness` është opsionale dhe skedari DIMACS mund t’i jepet një zgjidhësi SAT.

```bash
python3 detyra_2/seating_sat.py --instance mysafiret.json --output /tmp/mysafiret.cnf
```

## 3. Killer Sudoku me CSP

Modeli ka 81 variabla $X_{r,c}\in\{1,\ldots,9\}$. Vendoset `AllDifferent` për secilin rresht, kolonë dhe bllok 3×3. Për çdo kafaz $K$ vendoset `AllDifferent` për qelizat e tij dhe $\sum_{(r,c)\in K}X_{r,c}=S_K$. [Rregullat e Killer Sudoku](https://sudoku.com/killer)

Për secilin kafaz, programi gjeneron tuplat e renditura me shifra të ndryshme që japin shumën e kërkuar. Gjatë propagimit, një kandidat mbetet në domain vetëm nëse mbështetet nga një tuplë që përputhet me të gjitha domain-et e kafazit. Rreshtat, kolonat dhe blloqet përjashtojnë shifrat tashmë të caktuara dhe caktojnë një shifër kur ajo mund të shfaqet vetëm në një qelizë të njësisë. Kur propagimi ndalet, MRV zgjedh qelizën me më pak kandidatë dhe zgjidhësi degëzon me backtracking. Për të kontrolluar unicitetin, kërkimi vazhdon deri në shterimin e pemës ose deri te zgjidhja e dytë.

Instanca origjinale `data/killer.json` ka 26 kafaze, me koordinata që fillojnë prej 1. Kërkimi vizitoi 1 967 nyje dhe gjeti një zgjidhje unike.

```text
6 3 4 | 9 1 5 | 8 7 2
9 1 5 | 8 7 2 | 6 3 4
8 7 2 | 6 3 4 | 9 1 5
------+-------+------
3 4 9 | 1 5 8 | 7 2 6
1 5 8 | 7 2 6 | 3 4 9
7 2 6 | 3 4 9 | 1 5 8
------+-------+------
4 9 1 | 5 8 7 | 2 6 3
5 8 7 | 2 6 3 | 4 9 1
2 6 3 | 4 9 1 | 5 8 7
```

```bash
python3 detyra_2/killer_sudoku.py kafazet.json
```
