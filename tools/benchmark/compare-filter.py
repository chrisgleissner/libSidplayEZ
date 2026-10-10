#!/usr/bin/env python3
"""Checks whether libSidplayEZ's filter-off template renders the same audio as the filter-on one.

ultraSID renders a sub-tune with setTuneNumber(song, useFilter=false) when an offline scan found
that no voice is ever routed to the filter ($D417 & 7 == 0). This script renders each tune both
ways, reports the routing bits the tune actually used, and compares the two renders.

usage: compare-filter.py <tune.sid>:<song> [...]
Environment: ROMS (required), BIN (default .work/bin), SECONDS_AUDIO (default 20)
"""
import array, json, math, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.environ.get("BIN", f"{HERE}/.work/bin")
ROMS = os.environ["ROMS"]
SECONDS = os.environ.get("SECONDS_AUDIO", "20")


def render(tune, song, mode, dump):
    env = dict(os.environ, DUMP=dump, TRACE_ROUTING="1")
    p = subprocess.run([f"{BIN}/bench-ez-O3-clang18", tune, song, SECONDS, ROMS, mode],
                       capture_output=True, text=True, check=True, env=env)
    routed = int(p.stderr.strip().split("routedOr=")[-1])
    return json.loads(p.stdout), routed, array.array("f", open(dump, "rb").read())


with tempfile.TemporaryDirectory() as tmp:
    for arg in sys.argv[1:]:
        tune, song = arg.rsplit(":", 1)
        on, routed, a = render(tune, song, "filter", f"{tmp}/on.f32")
        off, _, b = render(tune, song, "nofilter", f"{tmp}/off.f32")
        name = os.path.basename(tune)
        saved = 1 - off["instructions"] / on["instructions"]
        if a == b:
            print(f"{name}#{song}: routed={routed} identical; filter-off saves {saved*100:.1f}% instructions")
            continue
        n = min(len(a), len(b))
        ma, mb = sum(a[:n]) / n, sum(b[:n]) / n
        va = sum((x - ma) ** 2 for x in a[:n])
        g = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / va
        resid = math.sqrt(sum((y - mb - g * (x - ma)) ** 2 for x, y in zip(a, b)) / n)
        sig = math.sqrt(va / n)
        print(f"{name}#{song}: routed={routed} DIFFERENT; best-fit gain {g:.4f}, residual {20*math.log10(resid/sig):.1f} dB "
              f"relative to signal; filter-off saves {saved*100:.1f}% instructions")
