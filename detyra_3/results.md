# Rezultatet e Detyrës 3

Koha tregon medianën e 5 matjeve për çdo rast. Të dy algoritmet kanë të njëjtin vlerësim dhe rend lëvizjesh. Koha mat vetëm kërkimin. Vlera pozitive favorizon të bardhën.

## E bardha në radhë

| Thellësia | Algoritmi | Nyje | Koha (ms) | Lëvizja | PV | Vlera (cp) | Më pak nyje | Përshpejtimi |
| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | MiniMax | 9 | 0.273 | Qxd5 | 1. Qxd5 | +931 | — | — |
| 1 | Alpha-Beta | 9 | 0.270 | Qxd5 | 1. Qxd5 | +931 | 0.0% | 1.01× |
| 2 | MiniMax | 214 | 6.062 | Qxd5 | 1. Qxd5 Kh8 | +923 | — | — |
| 2 | Alpha-Beta | 25 | 0.558 | Qxd5 | 1. Qxd5 Kh8 | +923 | 88.3% | 10.86× |
| 3 | MiniMax | 4547 | 123.042 | Qxd5 | 1. Qxd5 f6 2. Qf7+ | +967 | — | — |
| 3 | Alpha-Beta | 245 | 6.108 | Qxd5 | 1. Qxd5 f6 2. Qf7+ | +967 | 94.6% | 20.14× |
| 4 | MiniMax | 109986 | 2984.459 | Qxd5 | 1. Qxd5 f5 2. f4 Kh8 | +931 | — | — |
| 4 | Alpha-Beta | 644 | 12.898 | Qxd5 | 1. Qxd5 f5 2. f4 Kh8 | +931 | 99.4% | 231.39× |

## E zeza në radhë

| Thellësia | Algoritmi | Nyje | Koha (ms) | Lëvizja | PV | Vlera (cp) | Më pak nyje | Përshpejtimi |
| ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | MiniMax | 29 | 0.856 | Qxf3+ | 1...Qxf3+ | -946 | — | — |
| 1 | Alpha-Beta | 29 | 0.871 | Qxf3+ | 1...Qxf3+ | -946 | 0.0% | 0.98× |
| 2 | MiniMax | 508 | 14.458 | Qg5+ | 1...Qg5+ 2. Kh1 | +11 | — | — |
| 2 | Alpha-Beta | 180 | 4.923 | Qg5+ | 1...Qg5+ 2. Kh1 | +11 | 64.6% | 2.94× |
| 3 | MiniMax | 12720 | 393.763 | Qxd4 | 1...Qxd4 2. Kh1 Qxf2 | -223 | — | — |
| 3 | Alpha-Beta | 3003 | 89.954 | Qxd4 | 1...Qxd4 2. Kh1 Qxf2 | -223 | 76.4% | 4.38× |
| 4 | MiniMax | 289748 | 9310.182 | Qxd4 | 1...Qxd4 2. Kh3 Qd7+ 3. Qf5 | -85 | — | — |
| 4 | Alpha-Beta | 13344 | 439.457 | Qxd4 | 1...Qxd4 2. Kh3 Qd7+ 3. Qf5 | -85 | 95.4% | 21.19× |
