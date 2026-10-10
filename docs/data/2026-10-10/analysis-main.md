## Instructions per audio second (millions, median)

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 945 | 587 | 1,725 | 822 | 260 | 789 | 875 | 587 | 928 | 123 |
| Cybernoid_II | 941 | 592 | 1,703 | 818 | 261 | 780 | 865 | 592 | 921 | 123 |
| A_Trace_of_Space | 927 | 583 | 1,685 | 804 | 259 | 771 | 856 | 583 | 909 | 122 |
| Ad_Astra | 859 | 532 | 1,539 | 736 | 258 | 697 | 783 | 532 | 835 | 121 |
| Wizball#4 | 923 | 579 | 1,679 | 800 | 260 | 765 | 850 | 579 | 902 | 121 |
| Master_of_the_Lamps | 950 | 600 | 1,703 | 824 | 258 | 779 | 870 | 600 | 923 | 114 |
| Arkanoid | 942 | 587 | 1,727 | 819 | 270 | 786 | 871 | 587 | 923 | 125 |
| Storebror | 913 | 593 | 1,668 | 789 | 302 | 751 | 837 | 592 | 888 | 144 |
| Phat_Frog_2SID | 1,611 | 984 | 2,863 | 1,369 | 307 | 1,303 | 1,473 | 984 | 1,578 | 157 |
| Countryside_3SID | 2,323 | 1,426 | 4,190 | 1,970 | 344 | 1,884 | 2,141 | 1,426 | 2,295 | 185 |

## Render CPU ms per audio second (median) = % of one core at realtime / 10

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 116.7 | 76.2 | 243.0 | 102.8 | 41.1 | 108.9 | 121.1 | 56.7 | 99.3 | 14.5 |
| Cybernoid_II | 96.1 | 71.6 | 192.2 | 93.8 | 40.7 | 89.5 | 94.1 | 70.4 | 109.5 | 13.9 |
| A_Trace_of_Space | 97.8 | 63.1 | 187.6 | 84.9 | 33.4 | 85.7 | 96.6 | 60.9 | 101.4 | 15.1 |
| Ad_Astra | 78.1 | 54.3 | 153.7 | 68.0 | 32.7 | 68.9 | 76.4 | 54.6 | 86.1 | 14.7 |
| Wizball#4 | 100.8 | 67.1 | 190.4 | 89.5 | 35.1 | 87.9 | 103.6 | 67.5 | 108.6 | 14.9 |
| Master_of_the_Lamps | 104.9 | 68.6 | 195.5 | 96.6 | 35.4 | 90.8 | 98.6 | 74.5 | 104.6 | 13.6 |
| Arkanoid | 95.7 | 61.9 | 196.9 | 85.8 | 41.6 | 82.6 | 95.3 | 61.0 | 99.9 | 17.1 |
| Storebror | 100.9 | 70.1 | 203.8 | 90.6 | 51.3 | 91.9 | 102.5 | 71.9 | 108.0 | 18.6 |
| Phat_Frog_2SID | 185.7 | 106.1 | 293.9 | 120.7 | 38.3 | 123.4 | 139.5 | 100.6 | 157.6 | 17.1 |
| Countryside_3SID | 189.7 | 131.7 | 390.3 | 181.2 | 37.8 | 170.5 | 194.1 | 129.9 | 215.5 | 19.2 |

## Core cycles per audio second (millions, median)

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 484 | 316 | 987 | 427 | 168 | 452 | 502 | 237 | 416 | 60 |
| Cybernoid_II | 402 | 299 | 766 | 393 | 166 | 374 | 394 | 294 | 458 | 58 |
| A_Trace_of_Space | 410 | 264 | 743 | 355 | 134 | 358 | 404 | 255 | 425 | 63 |
| Ad_Astra | 327 | 227 | 608 | 284 | 132 | 288 | 320 | 228 | 360 | 62 |
| Wizball#4 | 422 | 281 | 759 | 375 | 142 | 368 | 433 | 283 | 455 | 62 |
| Master_of_the_Lamps | 439 | 287 | 784 | 404 | 143 | 380 | 413 | 311 | 438 | 57 |
| Arkanoid | 400 | 259 | 786 | 359 | 169 | 346 | 399 | 255 | 418 | 71 |
| Storebror | 422 | 293 | 814 | 379 | 209 | 385 | 429 | 301 | 452 | 78 |
| Phat_Frog_2SID | 777 | 444 | 1,177 | 506 | 155 | 517 | 585 | 421 | 660 | 71 |
| Countryside_3SID | 795 | 551 | 1,561 | 758 | 152 | 714 | 813 | 544 | 903 | 80 |

## x realtime (audio seconds per CPU second, median)

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 8.6 | 13.1 | 4.1 | 9.7 | 24.3 | 9.2 | 8.3 | 17.6 | 10.1 | 69.2 |
| Cybernoid_II | 10.4 | 14.0 | 5.2 | 10.7 | 24.5 | 11.2 | 10.6 | 14.2 | 9.1 | 71.8 |
| A_Trace_of_Space | 10.2 | 15.8 | 5.3 | 11.8 | 29.9 | 11.7 | 10.4 | 16.4 | 9.9 | 66.4 |
| Ad_Astra | 12.8 | 18.4 | 6.5 | 14.7 | 30.6 | 14.5 | 13.1 | 18.3 | 11.6 | 67.8 |
| Wizball#4 | 9.9 | 14.9 | 5.3 | 11.2 | 28.5 | 11.4 | 9.7 | 14.8 | 9.2 | 66.9 |
| Master_of_the_Lamps | 9.5 | 14.6 | 5.1 | 10.4 | 28.2 | 11.0 | 10.1 | 13.4 | 9.6 | 73.8 |
| Arkanoid | 10.5 | 16.2 | 5.1 | 11.7 | 24.1 | 12.1 | 10.5 | 16.4 | 10.0 | 58.6 |
| Storebror | 9.9 | 14.3 | 4.9 | 11.0 | 19.5 | 10.9 | 9.8 | 13.9 | 9.3 | 53.8 |
| Phat_Frog_2SID | 5.4 | 9.4 | 3.4 | 8.3 | 26.1 | 8.1 | 7.2 | 9.9 | 6.3 | 58.6 |
| Countryside_3SID | 5.3 | 7.6 | 2.6 | 5.5 | 26.4 | 5.9 | 5.2 | 7.7 | 4.6 | 52.0 |

## Ratio to upstream 3.1.1 clang -O3 resample (instructions, cpu) — <1 means faster than upstream

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 1.08 / 0.96 | 0.67 / 0.63 | 1.97 / 2.01 | 0.94 / 0.85 | 0.30 / 0.34 | 0.90 / 0.90 | 1.00 / 1.00 | 0.67 / 0.47 | 1.06 / 0.82 | 0.14 / 0.12 |
| Cybernoid_II | 1.09 / 1.02 | 0.68 / 0.76 | 1.97 / 2.04 | 0.95 / 1.00 | 0.30 / 0.43 | 0.90 / 0.95 | 1.00 / 1.00 | 0.68 / 0.75 | 1.06 / 1.16 | 0.14 / 0.15 |
| A_Trace_of_Space | 1.08 / 1.01 | 0.68 / 0.65 | 1.97 / 1.94 | 0.94 / 0.88 | 0.30 / 0.35 | 0.90 / 0.89 | 1.00 / 1.00 | 0.68 / 0.63 | 1.06 / 1.05 | 0.14 / 0.16 |
| Ad_Astra | 1.10 / 1.02 | 0.68 / 0.71 | 1.97 / 2.01 | 0.94 / 0.89 | 0.33 / 0.43 | 0.89 / 0.90 | 1.00 / 1.00 | 0.68 / 0.71 | 1.07 / 1.13 | 0.15 / 0.19 |
| Wizball#4 | 1.09 / 0.97 | 0.68 / 0.65 | 1.98 / 1.84 | 0.94 / 0.86 | 0.31 / 0.34 | 0.90 / 0.85 | 1.00 / 1.00 | 0.68 / 0.65 | 1.06 / 1.05 | 0.14 / 0.14 |
| Master_of_the_Lamps | 1.09 / 1.06 | 0.69 / 0.69 | 1.96 / 1.98 | 0.95 / 0.98 | 0.30 / 0.36 | 0.90 / 0.92 | 1.00 / 1.00 | 0.69 / 0.76 | 1.06 / 1.06 | 0.13 / 0.14 |
| Arkanoid | 1.08 / 1.00 | 0.67 / 0.65 | 1.98 / 2.06 | 0.94 / 0.90 | 0.31 / 0.44 | 0.90 / 0.87 | 1.00 / 1.00 | 0.67 / 0.64 | 1.06 / 1.05 | 0.14 / 0.18 |
| Storebror | 1.09 / 0.98 | 0.71 / 0.68 | 1.99 / 1.99 | 0.94 / 0.88 | 0.36 / 0.50 | 0.90 / 0.90 | 1.00 / 1.00 | 0.71 / 0.70 | 1.06 / 1.05 | 0.17 / 0.18 |
| Phat_Frog_2SID | 1.09 / 1.33 | 0.67 / 0.76 | 1.94 / 2.11 | 0.93 / 0.87 | 0.21 / 0.27 | 0.88 / 0.88 | 1.00 / 1.00 | 0.67 / 0.72 | 1.07 / 1.13 | 0.11 / 0.12 |
| Countryside_3SID | 1.09 / 0.98 | 0.67 / 0.68 | 1.96 / 2.01 | 0.92 / 0.93 | 0.16 / 0.19 | 0.88 / 0.88 | 1.00 / 1.00 | 0.67 / 0.67 | 1.07 / 1.11 | 0.09 / 0.10 |
| **geomean** | **1.09 / 1.03** | **0.68 / 0.69** | **1.97 / 2.00** | **0.94 / 0.90** | **0.28 / 0.35** | **0.90 / 0.89** | **1.00 / 1.00** | **0.68 / 0.66** | **1.06 / 1.06** | **0.13 / 0.15** |

## Init (load + reset/setTuneNumber) wall ms / cpu ms, median

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 437 / 696 | 493 / 659 | 1100 / 875 | 376 / 668 | 42 / 39 | 341 / 664 | 378 / 664 | 389 / 603 | 257 / 694 | 3 / 3 |
| Cybernoid_II | 257 / 685 | 328 / 633 | 722 / 763 | 270 / 693 | 20 / 35 | 266 / 729 | 268 / 680 | 341 / 632 | 263 / 673 | 4 / 4 |
| A_Trace_of_Space | 278 / 718 | 309 / 616 | 686 / 723 | 262 / 724 | 17 / 29 | 258 / 674 | 268 / 648 | 282 / 586 | 285 / 746 | 3 / 3 |
| Ad_Astra | 242 / 684 | 249 / 563 | 682 / 722 | 245 / 660 | 18 / 32 | 237 / 663 | 246 / 661 | 242 / 551 | 266 / 675 | 4 / 4 |
| Wizball#4 | 281 / 699 | 291 / 594 | 705 / 746 | 256 / 723 | 16 / 29 | 254 / 719 | 266 / 692 | 278 / 595 | 272 / 693 | 3 / 3 |
| Master_of_the_Lamps | 267 / 720 | 250 / 569 | 716 / 751 | 263 / 677 | 17 / 31 | 257 / 707 | 264 / 720 | 270 / 561 | 240 / 669 | 3 / 3 |
| Arkanoid | 271 / 726 | 270 / 570 | 712 / 752 | 252 / 694 | 21 / 37 | 270 / 686 | 265 / 692 | 252 / 558 | 255 / 690 | 4 / 4 |
| Storebror | 273 / 718 | 256 / 562 | 710 / 747 | 255 / 689 | 18 / 32 | 272 / 717 | 263 / 678 | 265 / 557 | 265 / 676 | 3 / 3 |
| Phat_Frog_2SID | 314 / 742 | 437 / 738 | 840 / 882 | 289 / 757 | 24 / 39 | 278 / 748 | 293 / 725 | 407 / 720 | 306 / 752 | 5 / 5 |
| Countryside_3SID | 328 / 779 | 565 / 871 | 1002 / 1039 | 323 / 779 | 30 / 46 | 313 / 724 | 329 / 768 | 528 / 842 | 334 / 789 | 10 / 10 |

## Spread: max/min renderCpuMs across reps

- up 3.1.1 gcc13 -O2 resample: cpu spread median 1.703 max 1.828; instr spread max 1.0000
- EZ clang18 -O2 -msse4.2: cpu spread median 1.579 max 1.725; instr spread max 1.0000
- wasm 1.0.1 residfp (3.0.2): cpu spread median 1.671 max 1.824; instr spread max 1.0006
- up 3.1.1 gcc13 -O3 -msse4.2 resample: cpu spread median 1.669 max 1.798; instr spread max 1.0000
- wasm 1.0.1 sidlite (3.0.2): cpu spread median 1.488 max 1.604; instr spread max 1.0018
- up 3.1.1 clang18 -O3 -msse4.2 interpolate: cpu spread median 1.631 max 1.843; instr spread max 1.0000
- up 3.1.1 clang18 -O3 -msse4.2 resample: cpu spread median 1.673 max 1.886; instr spread max 1.0000
- EZ clang18 -O3 -msse4.2: cpu spread median 1.606 max 1.735; instr spread max 1.0000
- up 3.0.2 clang18 -O3 resample: cpu spread median 1.660 max 1.734; instr spread max 1.0000
- up 3.1.1 clang18 -O3 -msse4.2 sidlite: cpu spread median 1.560 max 1.647; instr spread max 1.0000

## rms / maxRss / chips

Commando up-resample: rms=0.1456 rss=25MB ; EZ: rms=0.1086 rss=25MB ; wasm: rms=0.1456 rss=87MB ; up-resample: rms=0.1456 rss=25MB ; wasm: rms=0.1523 rss=65MB ; up-interpolate: rms=0.1457 rss=25MB ; up-resample: rms=0.1456 rss=25MB ; EZ: rms=0.1086 rss=25MB ; up-resample: rms=0.1456 rss=25MB ; up-sidlite: rms=0.1523 rss=13MB
Cybernoid_II up-resample: rms=0.0781 rss=25MB ; EZ: rms=0.0709 rss=25MB ; wasm: rms=0.0781 rss=87MB ; up-resample: rms=0.0781 rss=25MB ; wasm: rms=0.0982 rss=65MB ; up-interpolate: rms=0.0781 rss=25MB ; up-resample: rms=0.0781 rss=25MB ; EZ: rms=0.0709 rss=25MB ; up-resample: rms=0.0781 rss=25MB ; up-sidlite: rms=0.0982 rss=13MB
A_Trace_of_Space up-resample: rms=0.1240 rss=25MB ; EZ: rms=0.1034 rss=25MB ; wasm: rms=0.1240 rss=87MB ; up-resample: rms=0.1240 rss=25MB ; wasm: rms=0.1358 rss=65MB ; up-interpolate: rms=0.1241 rss=25MB ; up-resample: rms=0.1240 rss=25MB ; EZ: rms=0.1034 rss=25MB ; up-resample: rms=0.1240 rss=25MB ; up-sidlite: rms=0.1358 rss=13MB
Ad_Astra up-resample: rms=0.1208 rss=25MB ; EZ: rms=0.1218 rss=25MB ; wasm: rms=0.1208 rss=87MB ; up-resample: rms=0.1208 rss=25MB ; wasm: rms=0.1537 rss=65MB ; up-interpolate: rms=0.1209 rss=25MB ; up-resample: rms=0.1208 rss=25MB ; EZ: rms=0.1218 rss=25MB ; up-resample: rms=0.1208 rss=25MB ; up-sidlite: rms=0.1537 rss=13MB
Wizball#4 up-resample: rms=0.1222 rss=25MB ; EZ: rms=0.1081 rss=25MB ; wasm: rms=0.1222 rss=87MB ; up-resample: rms=0.1222 rss=25MB ; wasm: rms=0.2020 rss=66MB ; up-interpolate: rms=0.1223 rss=25MB ; up-resample: rms=0.1222 rss=25MB ; EZ: rms=0.1081 rss=25MB ; up-resample: rms=0.1222 rss=25MB ; up-sidlite: rms=0.2020 rss=13MB
Master_of_the_Lamps up-resample: rms=0.0982 rss=25MB ; EZ: rms=0.0950 rss=25MB ; wasm: rms=0.0982 rss=87MB ; up-resample: rms=0.0982 rss=25MB ; wasm: rms=0.1344 rss=65MB ; up-interpolate: rms=0.0982 rss=25MB ; up-resample: rms=0.0982 rss=25MB ; EZ: rms=0.0950 rss=25MB ; up-resample: rms=0.0982 rss=25MB ; up-sidlite: rms=0.1344 rss=13MB
Arkanoid up-resample: rms=0.2409 rss=25MB ; EZ: rms=0.2176 rss=25MB ; wasm: rms=0.2410 rss=88MB ; up-resample: rms=0.2409 rss=25MB ; wasm: rms=0.1957 rss=65MB ; up-interpolate: rms=0.2411 rss=25MB ; up-resample: rms=0.2409 rss=25MB ; EZ: rms=0.2176 rss=25MB ; up-resample: rms=0.2410 rss=25MB ; up-sidlite: rms=0.1957 rss=13MB
Storebror up-resample: rms=0.0549 rss=25MB ; EZ: rms=0.0410 rss=25MB ; wasm: rms=0.0549 rss=87MB ; up-resample: rms=0.0549 rss=25MB ; wasm: rms=0.0917 rss=65MB ; up-interpolate: rms=0.0549 rss=25MB ; up-resample: rms=0.0549 rss=25MB ; EZ: rms=0.0410 rss=25MB ; up-resample: rms=0.0549 rss=25MB ; up-sidlite: rms=0.0917 rss=13MB
Phat_Frog_2SID up-resample: rms=0.0809 rss=25MB ; EZ: rms=0.0969 rss=25MB ; wasm: rms=0.0809 rss=87MB ; up-resample: rms=0.0809 rss=25MB ; wasm: rms=0.1082 rss=65MB ; up-interpolate: rms=0.0810 rss=25MB ; up-resample: rms=0.0809 rss=25MB ; EZ: rms=0.0969 rss=25MB ; up-resample: rms=0.0809 rss=25MB ; up-sidlite: rms=0.1082 rss=13MB
Countryside_3SID up-resample: rms=0.0241 rss=25MB ; EZ: rms=0.0370 rss=25MB ; wasm: rms=0.0241 rss=87MB ; up-resample: rms=0.0241 rss=25MB ; wasm: rms=0.0324 rss=65MB ; up-interpolate: rms=0.0241 rss=25MB ; up-resample: rms=0.0241 rss=25MB ; EZ: rms=0.0370 rss=25MB ; up-resample: rms=0.0241 rss=25MB ; up-sidlite: rms=0.0324 rss=13MB

load1 during run: min 1.8 median 4.1 max 18.5; n=400

## Background load during runs (bgBusyCores = busy logical CPUs excluding the benchmark)

| Config | bg median | bg min | bg max | preemptions/run median | cycles per cpu-second (GHz eff.) |
|---|---|---|---|---|---|
| up 3.1.1 gcc13 -O2 resample | 1.70 | 0.39 | 7.11 | 134 | 4.18 |
| EZ clang18 -O2 -msse4.2 | 1.89 | 0.40 | 7.23 | 176 | 4.18 |
| wasm 1.0.1 residfp (3.0.2) | 1.53 | 0.43 | 7.18 | 256 | - |
| up 3.1.1 gcc13 -O3 -msse4.2 resample | 1.58 | 0.38 | 7.36 | 136 | 4.18 |
| wasm 1.0.1 sidlite (3.0.2) | 1.98 | 0.33 | 7.35 | 40 | - |
| up 3.1.1 clang18 -O3 -msse4.2 interpolate | 1.15 | 0.36 | 7.22 | 131 | 4.19 |
| up 3.1.1 clang18 -O3 -msse4.2 resample | 1.38 | 0.38 | 7.25 | 154 | 4.19 |
| EZ clang18 -O3 -msse4.2 | 1.83 | 0.38 | 7.27 | 198 | 4.18 |
| up 3.0.2 clang18 -O3 resample | 1.34 | 0.40 | 7.24 | 158 | 4.19 |
| up 3.1.1 clang18 -O3 -msse4.2 sidlite | 1.41 | 0.24 | 7.11 | 13 | 4.18 |

## Paired CPU-time ratio vs upstream 3.1.1 clang -O3 resample, per tune: median [min..max] over reps

| Tune | up 3.1.1 gcc13 -O2 resample | EZ clang18 -O2 -msse4.2 | wasm 1.0.1 residfp (3.0.2) | up 3.1.1 gcc13 -O3 -msse4.2 resample | wasm 1.0.1 sidlite (3.0.2) | up 3.1.1 clang18 -O3 -msse4.2 interpolate | up 3.1.1 clang18 -O3 -msse4.2 resample | EZ clang18 -O3 -msse4.2 | up 3.0.2 clang18 -O3 resample | up 3.1.1 clang18 -O3 -msse4.2 sidlite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 1.02 [0.87..1.06] | 0.65 [0.60..0.66] | 2.13 [1.83..2.19] | 0.91 [0.79..0.93] | 0.34 [0.34..0.38] | 0.90 [0.87..0.93] | 1.00 [1.00..1.00] | 0.62 [0.39..0.67] | 1.07 [0.65..1.09] | 0.15 [0.10..0.16] |
| Cybernoid_II | 1.02 [1.01..1.02] | 0.71 [0.63..0.80] | 2.03 [1.97..2.07] | 0.91 [0.91..1.08] | 0.38 [0.31..0.47] | 0.94 [0.87..0.97] | 1.00 [1.00..1.00] | 0.71 [0.64..0.78] | 1.12 [1.06..1.21] | 0.15 [0.14..0.15] |
| A_Trace_of_Space | 1.01 [0.97..1.06] | 0.65 [0.63..0.68] | 1.97 [1.88..2.06] | 0.89 [0.84..0.97] | 0.35 [0.32..0.36] | 0.89 [0.87..0.92] | 1.00 [1.00..1.00] | 0.63 [0.63..0.65] | 1.06 [1.05..1.11] | 0.15 [0.14..0.16] |
| Ad_Astra | 1.01 [0.98..1.06] | 0.71 [0.64..0.72] | 2.03 [2.01..2.09] | 0.90 [0.88..0.91] | 0.43 [0.37..0.44] | 0.89 [0.87..0.92] | 1.00 [1.00..1.00] | 0.70 [0.65..0.74] | 1.11 [1.07..1.16] | 0.18 [0.15..0.20] |
| Wizball#4 | 0.99 [0.95..1.30] | 0.65 [0.54..0.71] | 1.82 [1.57..1.89] | 0.88 [0.69..0.92] | 0.34 [0.29..0.35] | 0.88 [0.68..0.92] | 1.00 [1.00..1.00] | 0.65 [0.55..0.67] | 1.07 [1.03..1.35] | 0.15 [0.14..0.16] |
| Master_of_the_Lamps | 1.03 [0.99..1.08] | 0.69 [0.65..1.05] | 1.91 [1.86..2.20] | 0.95 [0.90..1.58] | 0.35 [0.33..0.40] | 0.89 [0.86..1.39] | 1.00 [1.00..1.00] | 0.76 [0.68..1.01] | 1.03 [1.01..1.20] | 0.14 [0.13..0.15] |
| Arkanoid | 1.00 [1.00..1.01] | 0.65 [0.64..0.67] | 2.07 [2.03..2.14] | 0.90 [0.89..0.92] | 0.43 [0.40..0.45] | 0.87 [0.83..0.92] | 1.00 [1.00..1.00] | 0.64 [0.62..0.68] | 1.09 [1.01..1.11] | 0.18 [0.17..0.18] |
| Storebror | 1.00 [0.94..1.03] | 0.69 [0.68..0.70] | 2.02 [1.95..2.11] | 0.90 [0.86..0.94] | 0.49 [0.46..0.51] | 0.88 [0.84..0.95] | 1.00 [1.00..1.00] | 0.69 [0.68..0.74] | 1.07 [1.00..1.11] | 0.17 [0.17..0.20] |
| Phat_Frog_2SID | 1.08 [0.99..1.54] | 0.69 [0.64..0.82] | 2.03 [1.94..2.18] | 0.87 [0.86..0.89] | 0.26 [0.23..0.28] | 0.88 [0.85..0.89] | 1.00 [1.00..1.00] | 0.67 [0.64..0.77] | 1.10 [1.08..1.16] | 0.12 [0.11..0.12] |
| Countryside_3SID | 0.98 [0.95..1.00] | 0.67 [0.62..0.70] | 2.01 [1.95..2.02] | 0.85 [0.82..1.04] | 0.19 [0.17..0.20] | 0.86 [0.83..0.88] | 1.00 [1.00..1.00] | 0.67 [0.62..0.68] | 1.10 [1.03..1.14] | 0.10 [0.08..0.10] |
| **geomean** | **1.02** | **0.68** | **2.00** | **0.91** | **0.34** | **0.89** | **1.00** | **0.67** | **1.08** | **0.14** |

## Sensitivity of measured CPU time to background load

- runs: 400; Spearman rho(bgBusyCores, CPU-time deviation) = 0.80; OLS slope = 8.6% CPU time per extra busy background core
- |CPU-time deviation from cell median|: median 5.1%, 90th pct 54.5%
- native instruction-count spread across reps (max/min-1): median 0.0000%, max 0.0000%

## Headline geomean CPU-time ratio vs base: all runs vs quiet runs only (bgBusyCores < 1.50)

| Config | all runs | quiet runs | n quiet cells |
|---|---|---|---|
| up 3.1.1 gcc13 -O2 resample | 1.03 | 1.00 | 10 |
| EZ clang18 -O2 -msse4.2 | 0.69 | 0.68 | 10 |
| wasm 1.0.1 residfp (3.0.2) | 2.00 | 2.00 | 10 |
| up 3.1.1 gcc13 -O3 -msse4.2 resample | 0.90 | 0.90 | 10 |
| wasm 1.0.1 sidlite (3.0.2) | 0.35 | 0.35 | 10 |
| up 3.1.1 clang18 -O3 -msse4.2 interpolate | 0.89 | 0.89 | 10 |
| up 3.1.1 clang18 -O3 -msse4.2 resample | 1.00 | 1.00 | 10 |
| EZ clang18 -O3 -msse4.2 | 0.66 | 0.67 | 9 |
| up 3.0.2 clang18 -O3 resample | 1.06 | 1.09 | 10 |
| up 3.1.1 clang18 -O3 -msse4.2 sidlite | 0.15 | 0.15 | 10 |
