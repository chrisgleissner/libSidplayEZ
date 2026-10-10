## Instructions per audio second (millions, median)

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 875 | 587 | 439 |
| Cybernoid_II | 865 | 592 | 443 |
| A_Trace_of_Space | 856 | 583 | 434 |
| Ad_Astra | 783 | 532 | 438 |
| Wizball#4 | 850 | 579 | 430 |
| Master_of_the_Lamps | 870 | 600 | 446 |
| Arkanoid | 871 | 587 | 438 |
| Storebror | 837 | 592 | 443 |
| Phat_Frog_2SID | 1,473 | 984 | 797 |
| Countryside_3SID | 2,141 | 1,426 | 1,145 |

## Render CPU ms per audio second (median) = % of one core at realtime / 10

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 88.9 | 56.1 | 40.6 |
| Cybernoid_II | 95.0 | 64.3 | 42.1 |
| A_Trace_of_Space | 92.9 | 63.4 | 42.6 |
| Ad_Astra | 74.2 | 52.1 | 39.3 |
| Wizball#4 | 98.1 | 65.7 | 41.8 |
| Master_of_the_Lamps | 100.8 | 68.5 | 42.5 |
| Arkanoid | 86.8 | 57.9 | 43.0 |
| Storebror | 95.4 | 72.0 | 45.9 |
| Phat_Frog_2SID | 146.5 | 93.8 | 71.0 |
| Countryside_3SID | 191.7 | 131.4 | 100.7 |

## Core cycles per audio second (millions, median)

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 372 | 235 | 170 |
| Cybernoid_II | 398 | 269 | 176 |
| A_Trace_of_Space | 389 | 265 | 179 |
| Ad_Astra | 311 | 218 | 165 |
| Wizball#4 | 411 | 275 | 175 |
| Master_of_the_Lamps | 422 | 287 | 178 |
| Arkanoid | 364 | 242 | 180 |
| Storebror | 400 | 301 | 192 |
| Phat_Frog_2SID | 613 | 392 | 297 |
| Countryside_3SID | 804 | 550 | 422 |

## x realtime (audio seconds per CPU second, median)

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 11.2 | 17.8 | 24.6 |
| Cybernoid_II | 10.5 | 15.6 | 23.7 |
| A_Trace_of_Space | 10.8 | 15.8 | 23.5 |
| Ad_Astra | 13.5 | 19.2 | 25.4 |
| Wizball#4 | 10.2 | 15.2 | 23.9 |
| Master_of_the_Lamps | 9.9 | 14.6 | 23.5 |
| Arkanoid | 11.5 | 17.3 | 23.3 |
| Storebror | 10.5 | 13.9 | 21.8 |
| Phat_Frog_2SID | 6.8 | 10.7 | 14.1 |
| Countryside_3SID | 5.2 | 7.6 | 9.9 |

## Ratio to upstream 3.1.1 clang -O3 resample (instructions, cpu) — <1 means faster than upstream

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 1.00 / 1.00 | 0.67 / 0.63 | 0.50 / 0.46 |
| Cybernoid_II | 1.00 / 1.00 | 0.68 / 0.68 | 0.51 / 0.44 |
| A_Trace_of_Space | 1.00 / 1.00 | 0.68 / 0.68 | 0.51 / 0.46 |
| Ad_Astra | 1.00 / 1.00 | 0.68 / 0.70 | 0.56 / 0.53 |
| Wizball#4 | 1.00 / 1.00 | 0.68 / 0.67 | 0.51 / 0.43 |
| Master_of_the_Lamps | 1.00 / 1.00 | 0.69 / 0.68 | 0.51 / 0.42 |
| Arkanoid | 1.00 / 1.00 | 0.67 / 0.67 | 0.50 / 0.50 |
| Storebror | 1.00 / 1.00 | 0.71 / 0.75 | 0.53 / 0.48 |
| Phat_Frog_2SID | 1.00 / 1.00 | 0.67 / 0.64 | 0.54 / 0.48 |
| Countryside_3SID | 1.00 / 1.00 | 0.67 / 0.69 | 0.53 / 0.53 |
| **geomean** | **1.00 / 1.00** | **0.68 / 0.68** | **0.52 / 0.47** |

## Init (load + reset/setTuneNumber) wall ms / cpu ms, median

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 275 / 754 | 266 / 578 | 196 / 511 |
| Cybernoid_II | 257 / 724 | 261 / 580 | 216 / 517 |
| A_Trace_of_Space | 266 / 726 | 279 / 593 | 219 / 532 |
| Ad_Astra | 242 / 679 | 243 / 553 | 191 / 509 |
| Wizball#4 | 264 / 732 | 268 / 582 | 205 / 519 |
| Master_of_the_Lamps | 252 / 678 | 233 / 543 | 171 / 488 |
| Arkanoid | 264 / 755 | 239 / 549 | 185 / 495 |
| Storebror | 265 / 728 | 237 / 554 | 182 / 495 |
| Phat_Frog_2SID | 277 / 717 | 381 / 695 | 303 / 612 |
| Countryside_3SID | 335 / 770 | 551 / 863 | 401 / 719 |

## Spread: max/min renderCpuMs across reps

- up 3.1.1 clang18 -O3 -msse4.2 resample: cpu spread median 1.124 max 1.217; instr spread max 1.0000
- EZ clang18 -O3 -msse4.2 filter-on: cpu spread median 1.115 max 1.320; instr spread max 1.0000
- EZ clang18 -O3 -msse4.2 filter-off: cpu spread median 1.056 max 1.220; instr spread max 1.0000

## rms / maxRss / chips

Commando up-resample: rms=0.1456 rss=25MB ; EZ: rms=0.1086 rss=25MB ; EZ: rms=0.1079 rss=25MB
Cybernoid_II up-resample: rms=0.0781 rss=25MB ; EZ: rms=0.0709 rss=25MB ; EZ: rms=0.0978 rss=25MB
A_Trace_of_Space up-resample: rms=0.1240 rss=25MB ; EZ: rms=0.1034 rss=25MB ; EZ: rms=0.1234 rss=25MB
Ad_Astra up-resample: rms=0.1208 rss=25MB ; EZ: rms=0.1218 rss=25MB ; EZ: rms=0.1135 rss=25MB
Wizball#4 up-resample: rms=0.1222 rss=25MB ; EZ: rms=0.1081 rss=25MB ; EZ: rms=0.1682 rss=25MB
Master_of_the_Lamps up-resample: rms=0.0982 rss=25MB ; EZ: rms=0.0950 rss=25MB ; EZ: rms=0.1297 rss=25MB
Arkanoid up-resample: rms=0.2410 rss=25MB ; EZ: rms=0.2176 rss=25MB ; EZ: rms=0.2090 rss=25MB
Storebror up-resample: rms=0.0549 rss=25MB ; EZ: rms=0.0410 rss=25MB ; EZ: rms=0.0761 rss=25MB
Phat_Frog_2SID up-resample: rms=0.0809 rss=25MB ; EZ: rms=0.0969 rss=25MB ; EZ: rms=0.0961 rss=25MB
Countryside_3SID up-resample: rms=0.0241 rss=25MB ; EZ: rms=0.0370 rss=25MB ; EZ: rms=0.0581 rss=25MB

load1 during run: min 2.0 median 2.5 max 3.6; n=120

## Background load during runs (bgBusyCores = busy logical CPUs excluding the benchmark)

| Config | bg median | bg min | bg max | preemptions/run median | cycles per cpu-second (GHz eff.) |
|---|---|---|---|---|---|
| up 3.1.1 clang18 -O3 -msse4.2 resample | 0.70 | 0.38 | 2.93 | 142 | 4.19 |
| EZ clang18 -O3 -msse4.2 filter-on | 0.69 | 0.36 | 3.89 | 156 | 4.19 |
| EZ clang18 -O3 -msse4.2 filter-off | 0.58 | 0.34 | 2.36 | 132 | 4.19 |

## Paired CPU-time ratio vs upstream 3.1.1 clang -O3 resample, per tune: median [min..max] over reps

| Tune | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 filter-on | EZ clang18 -O3 -msse4.2 filter-off |
|---|---|---|---|
| Commando | 1.00 [1.00..1.00] | 0.62 [0.61..0.65] | 0.45 [0.39..0.47] |
| Cybernoid_II | 1.00 [1.00..1.00] | 0.67 [0.66..0.71] | 0.45 [0.44..0.48] |
| A_Trace_of_Space | 1.00 [1.00..1.00] | 0.68 [0.65..0.70] | 0.46 [0.44..0.48] |
| Ad_Astra | 1.00 [1.00..1.00] | 0.70 [0.69..0.75] | 0.54 [0.51..0.55] |
| Wizball#4 | 1.00 [1.00..1.00] | 0.67 [0.67..0.69] | 0.42 [0.38..0.44] |
| Master_of_the_Lamps | 1.00 [1.00..1.00] | 0.67 [0.65..0.69] | 0.42 [0.39..0.43] |
| Arkanoid | 1.00 [1.00..1.00] | 0.66 [0.62..0.68] | 0.50 [0.46..0.50] |
| Storebror | 1.00 [1.00..1.00] | 0.74 [0.66..0.87] | 0.48 [0.42..0.50] |
| Phat_Frog_2SID | 1.00 [1.00..1.00] | 0.66 [0.63..0.75] | 0.48 [0.45..0.50] |
| Countryside_3SID | 1.00 [1.00..1.00] | 0.70 [0.65..0.72] | 0.54 [0.49..0.58] |
| **geomean** | **1.00** | **0.68** | **0.47** |

## Sensitivity of measured CPU time to background load

- runs: 120; Spearman rho(bgBusyCores, CPU-time deviation) = 0.79; OLS slope = 6.5% CPU time per extra busy background core
- |CPU-time deviation from cell median|: median 1.8%, 90th pct 9.2%
- native instruction-count spread across reps (max/min-1): median 0.0000%, max 0.0000%

## Headline geomean CPU-time ratio vs base: all runs vs quiet runs only (bgBusyCores < 0.68)

| Config | all runs | quiet runs | n quiet cells |
|---|---|---|---|
| up 3.1.1 clang18 -O3 -msse4.2 resample | 1.00 | 1.00 | 9 |
| EZ clang18 -O3 -msse4.2 filter-on | 0.68 | 0.68 | 9 |
| EZ clang18 -O3 -msse4.2 filter-off | 0.47 | 0.47 | 9 |
