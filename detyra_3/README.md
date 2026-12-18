# Detyra 3 – MiniMax për shah

Pozicioni i detyrës përdoret me të bardhën ose me të zezën në radhë. Biblioteka Python Chess lexon FEN-in, gjeneron lëvizjet e ligjshme dhe zbulon përfundimin e lojës. Projekti implementon MiniMax dhe funksionin e vlerësimit. [Dokumentacioni i Python Chess](https://python-chess.readthedocs.io/en/latest/core.html)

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
python detyra_3/chess_search.py --depth 2 --side both
```

`--side` pranon edhe `white` dhe `black` për ta analizuar njërin skenar veçmas. Një njësi thellësie është një lëvizje nga një lojtar.

## Kërkimi dhe vlerësimi

E bardha maksimizon rezultatin dhe e zeza e minimizon. MiniMax provon çdo lëvizje të ligjshme deri në kufirin e thellësisë ose deri në përfundimin e lojës. Kur dy lëvizje kanë të njëjtën vlerë, zgjedh të parën sipas rendit të gjenerimit.

- Materiali vlerësohet në centipawn. Ushtari vlen 100, kali 320, oficeri 330, torra 500 dhe mbretëresha 900.
- Pozicioni i figurave vlerësohet sipas afërsisë me qendrën. Ushtarët marrin edhe bonus për përparimin.
- Siguria e mbretit penalizohet sipas katrorëve fqinjë që sulmohen dhe sipas shahut ndaj vetë mbretit.
- Mati merr përparësi ndaj vlerësimit të zakonshëm. Një mat më i shpejtë ka përparësi për palën fituese. Barazimet automatike marrin 0.

Rezultati pozitiv favorizon të bardhën. Lëvizja më e mirë është optimale brenda thellësisë së zgjedhur sipas këtij vlerësimi. Variacioni kryesor (PV) jep vijën e lëvizjeve të zgjedhura nga kërkimi. Numri i nyjeve përfshin rrënjën, gjendjet terminale dhe gjethet në kufirin e thellësisë. Koha në milisekonda matet gjatë kërkimit dhe përjashton formatimin e daljes.
