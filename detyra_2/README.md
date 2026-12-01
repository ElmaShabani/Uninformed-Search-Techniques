# Detyra 2 – Inteligjencë Artificiale

**03/12/2026**

Kërkim i informuar me A*, formulim SAT, programim me kufizime dhe kërkim lokal metaheuristik. Kodi përdor bibliotekën standarde të Python 3.10+.

Nga rrënja e projektit:

```bash
python3 detyra_2/blocked_queens.py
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
