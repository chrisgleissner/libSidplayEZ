#!/usr/bin/env python3
"""Runs every (tune, config) pair REPS times and appends one JSON line per run to $OUT.

Each (tune, rep) block runs every config back to back in shuffled order, so slow changes
in background load affect all configs of a block alike (analyze.py pairs them). Every run
also records the background CPU load present during it (bgBusyCores) and how often the
benchmark process was preempted (nivcsw).

Environment:
  HVSC         HVSC root (the directory containing MUSICIANS/)       required
  ROMS         directory with kernal.901227-03.bin, basic.901226-01.bin, characters.901225-01.bin  required
  WASM_DIST    libsidplayfp-wasm dist/ directory; wasm configs are skipped when unset
  BIN          benchmark binaries (default: .work/bin, as written by build.sh)
  OUT          results file (default: .work/results.jsonl)
  REPS         repetitions (default 4)
  SECONDS_AUDIO  rendered audio per run (default 30)
  SUPP=1       run the libSidplayEZ filter-on/filter-off comparison instead of the main matrix
  ONLY         comma-separated substrings; keep only matching config names
"""
import json, os, random, resource, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
HVSC = os.environ["HVSC"]
ROMS = os.environ["ROMS"]
WASM = os.environ.get("WASM_DIST")
BIN = os.environ.get("BIN", f"{HERE}/.work/bin")
SECONDS = float(os.environ.get("SECONDS_AUDIO", "30"))
REPS = int(os.environ.get("REPS", "4"))
OUT = os.environ.get("OUT", f"{HERE}/.work/results.jsonl")
PERF_TMP = f"{os.path.dirname(OUT) or '.'}/perf.tmp"

TUNES = [
    ("Commando", "MUSICIANS/H/Hubbard_Rob/Commando.sid", 1),
    ("Cybernoid_II", "MUSICIANS/T/Tel_Jeroen/Cybernoid_II.sid", 1),
    ("A_Trace_of_Space", "MUSICIANS/L/Laxity/A_Trace_of_Space.sid", 1),
    ("Ad_Astra", "MUSICIANS/J/Jammer/Ad_Astra.sid", 1),
    ("Wizball#4", "MUSICIANS/G/Galway_Martin/Wizball.sid", 4),
    ("Master_of_the_Lamps", "MUSICIANS/L/Lieblich_Russell/Master_of_the_Lamps.sid", 1),
    ("Arkanoid", "MUSICIANS/G/Galway_Martin/Arkanoid.sid", 1),
    ("Storebror", "MUSICIANS/M/Mahoney/Storebror.sid", 1),
    ("Phat_Frog_2SID", "MUSICIANS/A/A-Man/Phat_Frog_2SID.sid", 1),
    ("Countryside_3SID", "MUSICIANS/C/Chiummo_Gaetano/A_Walk_in_the_Countryside_3SID.sid", 1),
]

CONFIGS = [
    ("EZ clang18 -O3 -msse4.2", ["native", f"{BIN}/bench-ez-O3-clang18", "filter"]),
    ("EZ clang18 -O2 -msse4.2", ["native", f"{BIN}/bench-ez-O2-clang18", "filter"]),
    ("up 3.1.1 clang18 -O3 -msse4.2 resample", ["native", f"{BIN}/bench-up-latest-O3-sse42-clang", "resample"]),
    ("up 3.1.1 clang18 -O3 -msse4.2 interpolate", ["native", f"{BIN}/bench-up-latest-O3-sse42-clang", "interpolate"]),
    ("up 3.1.1 clang18 -O3 -msse4.2 sidlite", ["native", f"{BIN}/bench-up-latest-O3-sse42-clang", "sidlite"]),
    ("up 3.1.1 gcc13 -O3 -msse4.2 resample", ["native", f"{BIN}/bench-up-latest-O3-sse42-gcc", "resample"]),
    ("up 3.1.1 gcc13 -O2 resample", ["native", f"{BIN}/bench-up-latest-O2", "resample"]),
    ("up 3.0.2 clang18 -O3 resample", ["native", f"{BIN}/bench-up-v302-O3-clang", "resample"]),
    ("wasm 1.0.1 residfp (3.0.2)", ["wasm", WASM, "wasm-residfp"]),
    ("wasm 1.0.1 sidlite (3.0.2)", ["wasm", f"{WASM}/sidlite", "wasm-sidlite"]),
]

if os.environ.get("SUPP") == "1":
    # libSidplayEZ's filter-off template (ultraSID enables it per sub-tune from an offline scan)
    CONFIGS = [
        ("EZ clang18 -O3 -msse4.2 filter-on", ["native", f"{BIN}/bench-ez-O3-clang18", "filter"]),
        ("EZ clang18 -O3 -msse4.2 filter-off", ["native", f"{BIN}/bench-ez-O3-clang18", "nofilter"]),
        ("up 3.1.1 clang18 -O3 -msse4.2 resample", ["native", f"{BIN}/bench-up-latest-O3-sse42-clang", "resample"]),
    ]

if not WASM:
    CONFIGS = [c for c in CONFIGS if c[1][0] != "wasm"]

only = os.environ.get("ONLY")
if only:
    CONFIGS = [c for c in CONFIGS if any(o in c[0] for o in only.split(","))]


def perf_wrap(cmd):
    return ["perf", "stat", "-x", ",", "-e", "instructions:u,cycles:u", "-o", PERF_TMP, "--"] + cmd


def read_perf():
    vals = {}
    for line in open(PERF_TMP):
        parts = line.strip().split(",")
        if len(parts) > 2 and parts[0].isdigit():
            vals[parts[2].split(":")[0]] = int(parts[0])
    return vals


HZ = os.sysconf("SC_CLK_TCK")
NCPU = os.cpu_count()


def cpu_jiffies():
    f = open("/proc/stat").readline().split()[1:]
    v = list(map(int, f))
    idle = v[3] + v[4]  # idle + iowait
    return sum(v[:8]) - idle, sum(v[:8])


def run(cfg, tune, song, seconds):
    """Runs one measurement and records the background CPU load present during it."""
    busy0, tot0 = cpu_jiffies()
    ru0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.monotonic()
    r = _run(cfg, tune, song, seconds)
    wall = time.monotonic() - t0
    ru1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    busy1, tot1 = cpu_jiffies()
    own = (ru1.ru_utime - ru0.ru_utime) + (ru1.ru_stime - ru0.ru_stime)
    busyCores = (busy1 - busy0) / HZ / wall
    r["sysBusyCores"] = busyCores                      # all logical CPUs, incl. this run
    r["bgBusyCores"] = max(0.0, busyCores - own / wall)  # everything except this benchmark process tree
    r["nivcsw"] = ru1.ru_nivcsw - ru0.ru_nivcsw          # times the benchmark was preempted
    r["nvcsw"] = ru1.ru_nvcsw - ru0.ru_nvcsw
    r["childWallS"] = wall
    return r


def _run(cfg, tune, song, seconds):
    kind, path, extra = cfg
    if kind == "native":
        cmd = [path, f"{HVSC}/{tune}", str(song), str(seconds), ROMS] + ([extra] if extra else [])
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
        return json.loads(out.strip().splitlines()[-1])
    cmd = ["node", f"{HERE}/bench-wasm.mjs", path, f"{HVSC}/{tune}", str(song), str(seconds), ROMS, extra]
    out = subprocess.run(perf_wrap(cmd), capture_output=True, text=True, check=True).stdout
    r = json.loads(out.strip().splitlines()[-1])
    p = read_perf()
    r["procInstructions"], r["procCycles"] = p.get("instructions", 0), p.get("cycles", 0)
    return r


# wasm: process-level counters minus an init-only baseline run of the same tune
baselines = {}
for name, cfg in CONFIGS:
    if cfg[0] != "wasm":
        continue
    for label, tune, song in TUNES:
        bs = [_run(cfg, tune, song, 0) for _ in range(2)]
        baselines[(name, label)] = (min(b["procInstructions"] for b in bs), min(b["procCycles"] for b in bs))

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "a") as f:
    for rep in range(REPS):
        for label, tune, song in TUNES:
            order = CONFIGS[:]
            random.shuffle(order)
            for name, cfg in order:
                t = time.time()
                r = run(cfg, tune, song, SECONDS)
                if cfg[0] == "wasm":
                    bi, bc = baselines[(name, label)]
                    r["instructions"], r["cycles"] = r["procInstructions"] - bi, r["procCycles"] - bc
                r.update(config=name, tune=label, song=song, rep=rep, load1=os.getloadavg()[0])
                f.write(json.dumps(r) + "\n")
                f.flush()
                print(f"rep{rep} {label:22s} {name:45s} cpu={r['renderCpuMs']:8.0f}ms bg={r['bgBusyCores']:.2f} preempt={r['nivcsw']} {time.time()-t:5.1f}s", flush=True)
