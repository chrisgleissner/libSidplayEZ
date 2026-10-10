#!/usr/bin/env python3
"""Aggregates results.jsonl into markdown tables (median over reps)."""
import json, statistics, sys, collections

path = sys.argv[1]
rows = [json.loads(l) for l in open(path)]
by = collections.defaultdict(list)
for r in rows:
    by[(r["tune"], r["config"])].append(r)

tunes = list(dict.fromkeys(r["tune"] for r in rows))
configs = list(dict.fromkeys(r["config"] for r in rows))
REF = "EZ clang18 -O3 -msse4.2"
BASE = "up 3.1.1 clang18 -O3 -msse4.2 resample"


def med(t, c, k):
    v = [r[k] for r in by[(t, c)] if k in r]
    return statistics.median(v) if v else None


def metric(t, c, k):
    """per audio second"""
    a = med(t, c, "audioSec")
    m = med(t, c, k)
    return m / a if (a and m is not None) else None


def geomean(xs):
    xs = [x for x in xs if x]
    import math
    return math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None


print("## Instructions per audio second (millions, median)\n")
print("| Tune | " + " | ".join(configs) + " |")
print("|---" * (len(configs) + 1) + "|")
for t in tunes:
    print(f"| {t} | " + " | ".join(f"{metric(t,c,'instructions')/1e6:,.0f}" if metric(t,c,'instructions') else "-" for c in configs) + " |")

for key, title, fmt in [("renderCpuMs", "Render CPU ms per audio second (median) = % of one core at realtime / 10", "{:.1f}"),
                        ("cycles", "Core cycles per audio second (millions, median)", "{:,.0f}")]:
    print(f"\n## {title}\n")
    print("| Tune | " + " | ".join(configs) + " |")
    print("|---" * (len(configs) + 1) + "|")
    for t in tunes:
        cells = []
        for c in configs:
            m = metric(t, c, key)
            cells.append("-" if m is None else fmt.format(m / (1e6 if key == "cycles" else 1)))
        print(f"| {t} | " + " | ".join(cells) + " |")

print("\n## x realtime (audio seconds per CPU second, median)\n")
print("| Tune | " + " | ".join(configs) + " |")
print("|---" * (len(configs) + 1) + "|")
for t in tunes:
    print(f"| {t} | " + " | ".join(f"{1000/metric(t,c,'renderCpuMs'):.1f}" if metric(t,c,'renderCpuMs') else "-" for c in configs) + " |")

print("\n## Ratio to upstream 3.1.1 clang -O3 resample (instructions, cpu) — <1 means faster than upstream\n")
print("| Tune | " + " | ".join(configs) + " |")
print("|---" * (len(configs) + 1) + "|")
gi = collections.defaultdict(list); gc = collections.defaultdict(list)
for t in tunes:
    cells = []
    for c in configs:
        bi, bc = metric(t, BASE, "instructions"), metric(t, BASE, "renderCpuMs")
        ci, cc = metric(t, c, "instructions"), metric(t, c, "renderCpuMs")
        ri = ci / bi if (ci and bi) else None
        rc = cc / bc if (cc and bc) else None
        if ri: gi[c].append(ri)
        if rc: gc[c].append(rc)
        cells.append(f"{ri:.2f} / {rc:.2f}" if ri and rc else (f"- / {rc:.2f}" if rc else "-"))
    print(f"| {t} | " + " | ".join(cells) + " |")
print("| **geomean** | " + " | ".join(
    (f"**{geomean(gi[c]):.2f} / {geomean(gc[c]):.2f}**" if gi[c] else f"- / {geomean(gc[c]):.2f}") for c in configs) + " |")

print("\n## Init (load + reset/setTuneNumber) wall ms / cpu ms, median\n")
print("| Tune | " + " | ".join(configs) + " |")
print("|---" * (len(configs) + 1) + "|")
for t in tunes:
    print(f"| {t} | " + " | ".join(f"{med(t,c,'initWallMs'):.0f} / {med(t,c,'initCpuMs'):.0f}" for c in configs) + " |")

print("\n## Spread: max/min renderCpuMs across reps\n")
for c in configs:
    sp = [max(r["renderCpuMs"] for r in by[(t, c)]) / min(r["renderCpuMs"] for r in by[(t, c)]) for t in tunes if by[(t, c)]]
    spi = [max(r["instructions"] for r in by[(t, c)]) / min(r["instructions"] for r in by[(t, c)]) for t in tunes if by[(t, c)] and min(r.get("instructions", 0) for r in by[(t, c)]) > 0]
    print(f"- {c}: cpu spread median {statistics.median(sp):.3f} max {max(sp):.3f}; instr spread max {max(spi) if spi else 0:.4f}")

print("\n## rms / maxRss / chips\n")
for t in tunes:
    print(t, " ; ".join(f"{c.split(' ')[0]}{'-'+c.split(' ')[-1] if c.startswith('up') else ''}: rms={med(t,c,'rms'):.4f} rss={med(t,c,'maxRssMB') or 0:.0f}MB" for c in configs))
loads = [r["load1"] for r in rows]
print(f"\nload1 during run: min {min(loads):.1f} median {statistics.median(loads):.1f} max {max(loads):.1f}; n={len(rows)}")


# ---------------------------------------------------------------------------
# Background-noise analysis
# ---------------------------------------------------------------------------
if all("bgBusyCores" in r for r in rows):
    import math
    print("\n## Background load during runs (bgBusyCores = busy logical CPUs excluding the benchmark)\n")
    print("| Config | bg median | bg min | bg max | preemptions/run median | cycles per cpu-second (GHz eff.) |")
    print("|---|---|---|---|---|---|")
    for c in configs:
        rs = [r for r in rows if r["config"] == c]
        bg = [r["bgBusyCores"] for r in rs]
        pre = [r["nivcsw"] for r in rs]
        ghz = [r["cycles"] / (r["renderCpuMs"] * 1e6) for r in rs if r.get("cycles") and r["renderCpuMs"] > 0 and "wasm" not in c]
        print(f"| {c} | {statistics.median(bg):.2f} | {min(bg):.2f} | {max(bg):.2f} | {statistics.median(pre):.0f} | {statistics.median(ghz):.2f} |" if ghz else
              f"| {c} | {statistics.median(bg):.2f} | {min(bg):.2f} | {max(bg):.2f} | {statistics.median(pre):.0f} | - |")

    # Paired ratios: each (tune, rep) block ran every config back-to-back in shuffled order,
    # so a config/base ratio inside one block cancels load that changes slower than a block.
    print("\n## Paired CPU-time ratio vs upstream 3.1.1 clang -O3 resample, per tune: median [min..max] over reps\n")
    blocks = collections.defaultdict(dict)
    for r in rows:
        blocks[(r["tune"], r["rep"])][r["config"]] = r
    print("| Tune | " + " | ".join(configs) + " |")
    print("|---" * (len(configs) + 1) + "|")
    pairedAll = collections.defaultdict(list)
    for t in tunes:
        cells = []
        for c in configs:
            rr = [b[c]["renderCpuMs"] / b[BASE]["renderCpuMs"] for (tt, _), b in blocks.items() if tt == t and c in b and BASE in b]
            pairedAll[c] += [math.log(x) for x in rr]
            cells.append(f"{statistics.median(rr):.2f} [{min(rr):.2f}..{max(rr):.2f}]" if rr else "-")
        print(f"| {t} | " + " | ".join(cells) + " |")
    print("| **geomean** | " + " | ".join(f"**{math.exp(statistics.mean(pairedAll[c])):.2f}**" for c in configs) + " |")

    # Sensitivity of CPU time to background load: per run, deviation from the (tune, config) median.
    print("\n## Sensitivity of measured CPU time to background load\n")
    devs, bgs = [], []
    for (t, c), rs in by.items():
        m = statistics.median(r["renderCpuMs"] for r in rs)
        for r in rs:
            devs.append(r["renderCpuMs"] / m - 1)
            bgs.append(r["bgBusyCores"])

    def rank(xs):
        o = sorted(range(len(xs)), key=lambda i: xs[i]); rk = [0] * len(xs)
        for i, j in enumerate(o): rk[j] = i
        return rk

    def pearson(a, b):
        ma, mb = statistics.mean(a), statistics.mean(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        return num / den if den else 0

    slope = sum((x - statistics.mean(bgs)) * (y - statistics.mean(devs)) for x, y in zip(bgs, devs)) / sum((x - statistics.mean(bgs)) ** 2 for x in bgs)
    print(f"- runs: {len(devs)}; Spearman rho(bgBusyCores, CPU-time deviation) = {pearson(rank(bgs), rank(devs)):.2f}; "
          f"OLS slope = {slope*100:.1f}% CPU time per extra busy background core")
    print(f"- |CPU-time deviation from cell median|: median {statistics.median(abs(d) for d in devs)*100:.1f}%, 90th pct {sorted(abs(d) for d in devs)[int(0.9*len(devs))]*100:.1f}%")
    insDev = []
    for (t, c), rs in by.items():
        ins = [r["instructions"] for r in rs if r.get("instructions")]
        if len(ins) > 1 and "wasm" not in c:
            insDev.append(max(ins) / min(ins) - 1)
    if insDev:
        print(f"- native instruction-count spread across reps (max/min-1): median {statistics.median(insDev)*100:.4f}%, max {max(insDev)*100:.4f}%")

    # Recompute the headline ratios from quiet runs only (bgBusyCores below the overall median).
    cut = statistics.median(r["bgBusyCores"] for r in rows)
    print(f"\n## Headline geomean CPU-time ratio vs base: all runs vs quiet runs only (bgBusyCores < {cut:.2f})\n")
    print("| Config | all runs | quiet runs | n quiet cells |")
    print("|---|---|---|---|")
    for c in configs:
        allr, quiet = [], []
        for t in tunes:
            a = [r["renderCpuMs"] for r in by[(t, c)]]; b = [r["renderCpuMs"] for r in by[(t, BASE)]]
            qa = [r["renderCpuMs"] for r in by[(t, c)] if r["bgBusyCores"] < cut]
            qb = [r["renderCpuMs"] for r in by[(t, BASE)] if r["bgBusyCores"] < cut]
            if a and b: allr.append(statistics.median(a) / statistics.median(b))
            if qa and qb: quiet.append(statistics.median(qa) / statistics.median(qb))
        print(f"| {c} | {geomean(allr):.2f} | {geomean(quiet):.2f} | {len(quiet)} |" if quiet else f"| {c} | {geomean(allr):.2f} | - | 0 |")
