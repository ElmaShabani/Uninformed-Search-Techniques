# Detyra 3 – MiniMax dhe Alpha-Beta për shah

Pozicioni i detyrës përdoret me të bardhën ose me të zezën në radhë. Biblioteka Python Chess lexon FEN-in, gjeneron lëvizjet e ligjshme dhe zbulon përfundimin e lojës. Projekti implementon MiniMax, Alpha-Beta Pruning dhe funksionin e vlerësimit. [Dokumentacioni i Python Chess](https://python-chess.readthedocs.io/en/latest/core.html)

Dorëzimi më 24.12.2026.

```text
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1
8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 b - - 0 1
```

Figurat janë në të njëjtat vende për të dy skenarët. Në FEN, `w` vendos të bardhën në radhë dhe `b` vendos të zezën.

## Ekzekutimi

Nga rrënja e depos, me Python 3.10 ose më të ri.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r detyra_3/requirements.txt
python detyra_3/chess_search.py --depth 4 --side both --algorithm both
python detyra_3/benchmark.py --output detyra_3/results.md
```

`--side` pranon edhe `white` dhe `black` për ta analizuar njërin skenar veçmas. `--algorithm` pranon `minimax`, `alpha-beta` ose `both`. Një njësi thellësie është një lëvizje nga një lojtar.

## Kërkimi dhe vlerësimi

E bardha maksimizon rezultatin dhe e zeza e minimizon. MiniMax provon çdo lëvizje të ligjshme deri në kufirin e thellësisë ose deri në përfundimin e lojës. Kur dy lëvizje kanë të njëjtën vlerë, zgjedh të parën sipas rendit të gjenerimit.

Alpha-Beta përdor të njëjtin kërkim me dy kufij. `α` është kufiri i poshtëm i arritur për lojtarin që maksimizon, ndërsa `β` është kufiri i sipërm për lojtarin që minimizon. Kur `α ≥ β`, degët e mbetura në atë nyje s’mund ta përmirësojnë zgjedhjen që është tashmë në dispozicion dhe kërkimi i anashkalon.

- Materiali vlerësohet në centipawn. Ushtari vlen 100, kali 320, oficeri 330, torra 500 dhe mbretëresha 900.
- Pozicioni i figurave vlerësohet sipas afërsisë me qendrën. Ushtarët marrin edhe bonus për përparimin.
- Siguria e mbretit penalizohet sipas katrorëve fqinjë që sulmohen dhe sipas shahut ndaj vetë mbretit.
- Mati merr përparësi ndaj vlerësimit të zakonshëm. Një mat më i shpejtë ka përparësi për palën fituese. Barazimet automatike marrin 0.

Rezultati pozitiv favorizon të bardhën. Lëvizja më e mirë është optimale brenda thellësisë së zgjedhur sipas këtij vlerësimi. Variacioni kryesor (PV) jep vijën e lëvizjeve të zgjedhura nga kërkimi. Numri i nyjeve përfshin rrënjën, gjendjet terminale dhe gjethet në kufirin e thellësisë. Koha në milisekonda matet gjatë kërkimit dhe përjashton formatimin e daljes.

## Krahasimi i performancës

[Tabelat e matjeve](results.md) përmbajnë të dy skenarët në thellësitë 1–4. Për secilin rast raportohen nyjet, koha mediane e pesë ekzekutimeve, lëvizja më e mirë, PV-ja, vlera e pozicionit dhe përmirësimi me Alpha-Beta. Komanda e benchmark-ut mund t’i rigjenerojë tabelat dhe verifikon përputhjen e lëvizjes më të mirë dhe vlerës ndërmjet algoritmeve.

| Radha në thellësinë 4 | Lëvizja më e mirë | Vlera nga e bardha | Nyje MiniMax | Nyje Alpha-Beta | Më pak nyje |
| --- | --- | ---: | ---: | ---: | ---: |
| E bardha | `Qxd5` | +931 cp | 109 986 | 644 | 99,4% |
| E zeza | `Qxd4` | −85 cp | 289 748 | 13 344 | 95,4% |

Në thellësinë 1, të dy algoritmet vizituan të njëjtin numër nyjesh. Në thellësitë 2–4, Alpha-Beta ruajti lëvizjen më të mirë dhe vlerën e MiniMax-it në të dy skenarët, duke vizituar më pak nyje. Në thellësinë 4, koha mediane ra nga 2 984,459 ms në 12,898 ms për të bardhën dhe nga 9 310,182 ms në 439,457 ms për të zezën. Kohët janë nga një ekzekutim lokal me Python 3.13.1 në macOS arm64. Efekti i prerjes varet nga pozicioni dhe nga rendi në të cilin shqyrtohen lëvizjet.
