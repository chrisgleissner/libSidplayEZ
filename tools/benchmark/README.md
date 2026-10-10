# Benchmark tooling

These scripts measure the render cost of libSidplayEZ against upstream libsidplayfp
(native) and libsidplayfp-wasm. They produced the results in
[`docs/performance-and-upstream-comparison.md`](../../docs/performance-and-upstream-comparison.md).

This directory is specific to this fork. Nothing in it is referenced from `src/`, and no
upstream file is modified, so merging upstream libSidplayEZ changes cannot conflict with it.
All build output goes to `.work/` (git-ignored by `tools/benchmark/.gitignore`).

## Files

| File | Purpose |
|---|---|
| `bench.cpp` | One harness, compiled twice: with `-DBENCH_EZ` against `src/`, and against an installed upstream libsidplayfp v3. Renders N seconds at 48 kHz stereo and prints one JSON line with init time, render CPU and wall time, and user-space instruction and cycle counts (`perf_event_open`) for the render loop only. |
| `bench-wasm.mjs` | The same measurement for a libsidplayfp-wasm `dist/` directory under Node. |
| `build.sh` | Clones upstream libsidplayfp and libresidfp, builds the pinned variants, and compiles libSidplayEZ from `src/`. |
| `run.py` | Runs the tune × config matrix, records background CPU load per run, appends to a JSONL file. |
| `analyze.py` | Turns the JSONL into the Markdown tables used in the report, including the noise analysis. |
| `compare-filter.py` | Renders a tune with libSidplayEZ's filter-on and filter-off templates and reports whether the audio is identical. |
| `wasm/` | `build.sh` compiles libSidplayEZ to WebAssembly with the libsidplayfp-wasm release toolchain (Docker, Emscripten 3.1.74) to measure artifact size and required patches. `inline_thread.h` is the thread shim applied to a copy of `src/`; `bindings-ez.cpp` is a minimal embind binding. A measurement probe, not a supported build. |

## Requirements

- Linux with `perf_event_open` usable by the user (`/proc/sys/kernel/perf_event_paranoid` ≤ 2) and `perf` for the WASM runs.
- `clang++-18`, `g++`, `git`, autoconf/automake/libtool, `pkg-config`, `xa` (package `xa65`).
- Node 20 or later for the WASM runs.
- An HVSC copy and the C64 ROMs `kernal.901227-03.bin`, `basic.901226-01.bin`, `characters.901225-01.bin`.

## Usage

```bash
tools/benchmark/build.sh

export HVSC=~/C64Music ROMS=~/roms WASM_DIST=~/libsidplayfp-wasm/dist
python3 tools/benchmark/run.py                          # main matrix, 4 reps, 30 s per run
SUPP=1 OUT=tools/benchmark/.work/results-supp.jsonl \
    python3 tools/benchmark/run.py                      # filter-on vs filter-off
python3 tools/benchmark/analyze.py tools/benchmark/.work/results.jsonl

python3 tools/benchmark/compare-filter.py "$HVSC/MUSICIANS/H/Hubbard_Rob/Commando.sid:1"
```

## Measurement notes

- **Instructions are the primary metric.** User-space retired instructions do not depend on
  other processes, CPU frequency or SMT contention; across repetitions they vary by less
  than 0.01 %. CPU time and cycles are reported too, but on a loaded machine they include
  SMT and cache contention.
- **Background load is recorded per run.** `bgBusyCores` is the number of logical CPUs busy
  with other work during the run (from `/proc/stat`, minus the benchmark's own CPU time).
  `nivcsw` counts preemptions of the benchmark process.
- **Configs are paired.** Each (tune, repetition) block runs every config back to back in
  random order, and `analyze.py` reports ratios inside a block. Load that changes more slowly
  than a block cancels out.
- **WASM instruction counts** are process totals from `perf stat` minus an init-only run of
  the same tune, so they include the JIT's work during the render and are less precise
  than the native in-process counters.
- **The SSE flag.** libresidfp's `--with-simd=sse4` does not reach the compiler (the m4
  macro restores CXXFLAGS after appending the flag), so `build.sh` passes `-msse4.2` in
  CXXFLAGS directly.
- **libSidplayEZ build constraints.** It needs C++23 and does not link with GCC 13 (see the
  comment in `build.sh`), and on x86-64 it requires at least `-msse4.1` because the SSE4
  resampler kernel is compiled without a `target` attribute.
