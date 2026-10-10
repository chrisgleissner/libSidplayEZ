# libSidplayEZ compared with libsidplayfp and libsidplayfp-wasm

Changes in this fork, how current it is with upstream, measured performance, and which ideas are worth taking into libsidplayfp-wasm.

| | |
|---|---|
| Date | 2026-10-10 |
| libSidplayEZ | `main` at `4c8664c8` (2026-10-03), identical to Toddler-Boy/libSidplayEZ |
| libsidplayfp | latest tag `v3.1.1` (`732fa8ec`, 2026-08-30) |
| libresidfp | latest tag `v1.2.3` (`32c8525`, 2026-10-02) |
| libsidplayfp-wasm | 1.0.1, built from libsidplayfp `v3.0.2` + libresidfp `v1.1.2` |
| Tooling and raw data | [`tools/benchmark/`](../tools/benchmark/) and [`docs/data/2026-10-10/`](data/2026-10-10/) |

## Summary

**What the fork changed.** libSidplayEZ is a heavily restructured libsidplayfp for the ultraSID player. Its changes fall into four groups with very different evidence behind them:

1. **Performance.** The reSIDfp engine is templated on chip model and filter on/off, so the per-cycle path has no virtual calls or model branches and compiles into one inlined function. The filter routing is branchless, the 6581 integrator does less floating-point work, and the resampler has hand-written SSE4.1/AVX2/NEON kernels (section 3.1).
2. **Data-driven accuracy changes.** The combined-waveform parameters are identical to the latest libresidfp, and the strong 6581 saw+pulse option matches upstream's unreleased one (3.2).
3. **6581 analogue tuning and start-up handling chosen by ear.** Examples are envelope DC drift off, a 1 kΩ external filter, filter gain 0.92, leakage terms, slower charge leakage, a fixed power-on phase and a start-up declick. None of them cites a hardware measurement (3.3).
4. **Application features for ultraSID.** These include per-composer chip profiles chosen by file path, sidid, digi capture, save states and a float API (3.4). They make the output depend on the file path and on host-supplied data.

**Performance (measured on 10 HVSC tunes, 520 runs).** Built with the same compiler and flags, libSidplayEZ executes **0.68×** the instructions of libsidplayfp 3.1.1 + libresidfp 1.2.3 and uses **0.67×** the CPU time. The ratio holds on every tune, from a single-speed Hubbard tune to an 8-bit digi and a 3SID tune.
- Against the fastest upstream build measured (GCC `-O3 -msse4.2`) the saving is about 26 %.
- On this loaded i7-6700K, real-time playback of a single-SID tune costs 5.5–7.5 % of one core in libSidplayEZ, 7.6–12 % in upstream and 15–24 % in libsidplayfp-wasm.
- The WASM build costs about **1.85×** its native counterpart and about **3×** libSidplayEZ.
- The filter-off template saves a further quarter of the instructions. It does not render identical audio even for tunes that never use the filter: the residual is −29 to −37 dB (5.6, defect D5).
- Musical complexity hardly affects cost. The number of SIDs does.

The measurements were taken on a machine under normal desktop load. Background load was recorded per run and its effect quantified (Spearman ρ = 0.80 against CPU-time deviation). Conclusions rest on instruction counts, which repeat to within 0.0001 %, and on CPU-time ratios paired within randomised blocks; a quiet-runs-only recomputation gives the same ratios (5.2).

**Upstream currency.** The fork has not merged upstream since it was created in October 2023. Changes are ported by hand into reformatted code.
- The waveform data is fully current (October 2026).
- The C64 core is current to about libsidplayfp 3.0.0-beta, with three fixes missing: CIA serial port #268, the KERNAL-stub RTS table #224, and the 2024 CIA TOD fix.
- The analogue path deliberately follows its own model (section 4).

**Defects found in the fork.** Seven defects were found (3.6):
- the DAC leakage default is 100× too low;
- the MDAC saturation port is incomplete;
- an init time-out is about 935 emulated seconds instead of the 10 the comment states;
- an out-of-bounds mixer-table read;
- an unconditional filter offset;
- a save-state restore that leaves stale RAM;
- a GCC 13 build failure.

**For libsidplayfp-wasm** (section 6):
- **Bump the pins.** Move to libsidplayfp 3.1.1 / libresidfp 1.2.3. No new patches are needed, and the bump brings the only data-backed accuracy change the fork has.
- **Fix the determinism gap.** The shipped WASM build gives **different output when the same tune is rendered twice in the same module**: 17.6 % of samples differ, by up to 3 LSB (measured). The cause is a run-time dither index in libresidfp that persists across renders. The fork fixed this; upstream `main` removes the dither. Add a same-module test, document the fresh-module rule, and ask upstream for a stable backport.
- **Send performance ideas upstream rather than patching locally.** Candidates are the single-model table build and the integrator precision changes. Evaluate `-msimd128`.
- **Do not rebase libsidplayfp-wasm on the fork** (6.3). The compressed size would be the same, but SIDLite would be lost, the bindings and thread shims would need rewriting, and there would be no upstream release to verify against.
- **Take none of the fork's analogue tuning, start-up handling or API.** They conflict with the upstream-parity policy, and several of them contain defects (D1, D2, D4, D5).

**Open items.**
- Results on other CPUs (Apple Silicon, AMD) and in browsers were not measured.
- Whether the fork's tuned 6581 sounds closer to real chips was not tested against recordings.
- D1 and D5 might be intentional; that should be confirmed with the author.

## Contents

1. [Method and evidence levels](#1-method-and-evidence-levels)
2. [What the fork is](#2-what-the-fork-is)
3. [Changes compared with upstream](#3-changes-compared-with-upstream)
4. [Is the fork current with upstream?](#4-is-the-fork-current-with-upstream)
5. [Performance measurements](#5-performance-measurements)
6. [Recommendations for libsidplayfp-wasm](#6-recommendations-for-libsidplayfp-wasm)
7. [Limitations](#7-limitations)
8. [Reproducing the measurements](#8-reproducing-the-measurements)

## 1. Method and evidence levels

The source comparison was done against the latest upstream tags, not against upstream `main`, unless a section says otherwise. The fork point in this repository's history is `fac07693` (2023-10-17), the last upstream libsidplayfp commit before the first fork commit.

Every finding in this document carries one of these labels:

| Label | Meaning |
|---|---|
| **measured** | Reproduced on this machine with a program that is in `tools/benchmark/` or described in the text. |
| **code** | Established by reading the source at the stated reference. File and line numbers are given. |
| **commit** | Only the author's commit message supports it. |
| **inference** | A conclusion drawn from code or measurements but not tested directly. |

No hardware recordings of real SID chips were made for this review. Statements about accuracy therefore compare each change with upstream's documented measurements, not with new hardware data.

## 2. What the fork is

- **Origin.** libSidplayEZ is Michael Hartmann's fork of libsidplayfp. It is the engine of his player ultraSID. The first fork commit is `d388ce89` (2023-10-20).
- **Size of the change.** There are 309 commits after the fork point, 301 by Michael Hartmann and 8 build fixes by Roland Rabien. `git diff --stat fac07693 HEAD -- src` reports 231 files changed, 21,662 insertions and 30,284 deletions. The current `src/` has about 25,000 lines.
- **No upstream merge since the fork.** The only merge of upstream libsidplayfp in the history (`44a86f3b`, 2022) predates the fork. Every upstream change in the fork was ported by hand, often under the upstream commit title. The last broad synchronisation was `89f33cd9` (2024-12-25, "Lots of small updates to stay functionally identical to upstream"), at roughly libsidplayfp 2.12.
- **Reformatted throughout.** Practically every file was reformatted (tabs, spacing, `noexcept`, renamed members, `#pragma once`), so upstream patches never apply mechanically, even where the code is semantically unchanged. **code**
- **No build system and no tests.** The repository has no CMake, autotools, CI or test directory. Consumers compile `src/` directly. The only build file is `src/make-psiddrv.cmake`, which regenerates the checked-in PSID driver with ca65. Upstream ships unit tests and the VICE test-program runner; the fork removed both. **code**
- **Build requirements found while building it** (**measured**):
  - C++23 is needed, in exactly two calls (`std::string::contains` in `EZ/chip-profile-selector.cpp:105` and `std::ranges::contains` in `EZ/digi-selector.cpp:69`). Everything else is C++20.
  - On x86-64 it needs at least `-msse4.1`. The SSE4 resampler kernel in `SincResampler.h:118-122` uses SSE4.1 intrinsics without a `target` attribute, so it does not compile at the default x86-64 baseline. The AVX2 kernel is selected at run time and does not have this problem.
  - It does not build with GCC 13. `SID.h:115-126` declares `using CombinedWaveforms = enum : std::uint8_t {...}`. GCC does not give an unnamed enum declared through an alias-declaration a name for linkage purposes, so `Player::set6581CombinedWaveforms` gets a translation-unit-local signature. GCC rejects it ("declared using unnamed type, is used but never defined"), and with `-fpermissive` the link fails. Clang 18 builds and links it. Declaring a named enum (`enum CombinedWaveforms : std::uint8_t {...}`) fixes it.

## 3. Changes compared with upstream

The fork changes four kinds of things. They need to be judged separately, because they have very different evidence behind them.

| Kind | What | Evidence behind it |
|---|---|---|
| Performance | Templated, devirtualised reSIDfp; inlining; hand-written SIMD resampler kernels; one table set per chip model | **measured** here: about one third fewer instructions than upstream |
| Accuracy (data-driven) | Combined-waveform parameters; strong 6581 saw+pulse | Upstream hardware samplings; both now also exist upstream |
| Analogue-model tuning | 6581 DC model, filter gain, leakage terms, external filter, start-up behaviour | Listening; no hardware measurement is cited |
| Application layer | Per-composer chip profiles, overrides, digi capture, save states, float API | Product features of ultraSID |

### 3.1 Performance optimisations

The author describes the optimisations as "replaced some functions in the hot-loop with branchless versions" and "templates for 6581 vs 8580 and filter on/off". The code confirms this and shows more. Commit hashes are given so that each change can be inspected.

| # | Change | Where | Commits | Upstream equivalent |
|---|---|---|---|---|
| P1 | **SID engine templated on the filter type.** `reSIDfp::SID<FLT>` is instantiated four times: `Filter6581<true/false>` and `Filter8580<true/false>`. The chip model is a `static constexpr bool`, so the per-cycle loop in `SID<FLT>::clock()` (`SID.h:787-876`) has no virtual calls and no chip-model branches. `sidemu` is a virtual base with one `final` implementation per instantiation, so virtual dispatch happens once per register access or catch-up call, not once per cycle. | `SID.h`, `sidemu.h`, `player.cpp:466-514` | `eeb8fc68`, `94df9d2b`, `6b33b5fd` | Upstream holds both filters, selects one at run time through a `Filter*`, calls `getNormalizedMixerVoice` and `Integrator::solve` through virtual functions several times per cycle, and checks the chip model at run time. |
| P2 | **Filter compiled out** when `setTuneNumber(song, false)` is used. The filter clock then sums the voices straight into the volume table. ultraSID decides this per sub-tune from an offline scan of the `$D417` routing bits. See 5.6 for the measured saving and an output difference. | `Filter6581.h:376-383` | `eeb8fc68`, `086b4e9e` | Upstream `filter(sid, false)` still clocks the integrators. |
| P3 | **Branchless filter routing.** Voices are accumulated into `Vsum[routing bit]` instead of `if` chains, and the 256 possible routing/mode combinations are precomputed into `sumFltResults[256]`. | `Filter.h:104-119`, `Filter6581.h:397-439` | `e68ee205`, `fdaee829` | Upstream counts inputs and branches on each routing bit. |
| P4 | **Cheaper 6581 integrator.** The VCR current term `vcr_n_Ids_term` is a precomputed `uint16_t` table with uCox baked in, and the snake current factor is cached. This removes four double-to-int conversions and two current-factor computations per cycle. The author's commit reports 14 %. | `Integrator6581.h:221-284`, `FilterModelConfig6581.cpp` | `dcd7dffc` | Upstream recomputes `to_uint16(table[i] * vcr_mult)` and the current factor on every call. |
| P5 | **Hand-written resampler kernels.** The two-pass sinc resampler is the same design as upstream, with SSE4.1, AVX2 (selected at run time with CPUID and XGETBV) and NEON convolution kernels. Integer arithmetic makes them bit-exact with the scalar loop. | `SincResampler.h:97-199`, `EZ/config.h` | `29e331d6` | Upstream relies on compiler auto-vectorisation, with optional runtime dispatch (`--with-simd=runtime`). |
| P6 | **Inlining everywhere.** `sidinline` (`always_inline`) on the CPU micro-ops, banks, CIA, VIC, scheduler and reSIDfp. The CPU's memory bus is a concrete `final` class instead of a virtual interface. | ~47 files | `350ae3fa`, `13b51a31` | Partly ported from upstream's own speed-ups by vitamin-caig (`a2a98588`, `ebe11c73`, `819cae03`). |
| P7 | **One soft clip** at the final output instead of one per resampler stage. | `TwoPassSincResampler.h:76-95` | `73fb78cc` | Upstream made related changes around the same time (`fb6e6fe7`, `c747cf5a`). |
| P8 | **Filter tables per chip model, built once per process** (`std::call_once`) and shared by all players. The reSIDfp layer only needs the tables of the model in use (about 10.6 MB instead of about 21 MB for both). However, the `Player` constructor builds both models' tables up front (`player.cpp:47-52`) so that tunes start without waiting, so at player level both sets are built, as upstream does. Measured: the same 25 MB peak RSS as upstream, and 14 % less init CPU time (section 5.7). | `FilterModelConfig*.cpp`, `player.cpp` | `870768fb`, `40e2a799` | Upstream builds both sets for every SID, also as process-wide singletons. |
| P9 | **Removed features that cost time:** the builder system, the mixer's volume and dither, the zero-order resampler, the global resampler cache and its locks, CPU debug hooks. | many | `1ebee156`, `b3317935`, `54272f3e` | — |

Measured effect: see section 5. In short, the whole player executes **0.68 times** the instructions of upstream libsidplayfp 3.1.1 + libresidfp 1.2.3 built with the same compiler and flags, on every tune tested. **measured**

### 3.2 Accuracy changes backed by data

| Change | Status | Evidence |
|---|---|---|
| Combined-waveform parameters | All 30 parameter rows are identical to libresidfp v1.2.3 (`ced74f0b`, 2026-10-03). A separate check compiled both `WaveformCalculator.cpp` files and found 0 differing entries in all 6 × 5 × 4096 tables. | **measured**; upstream fits to hardware samplings |
| 6581 "ultra" (strong) saw+pulse | Same predicate as upstream `main`'s unreleased `enableStrongPS` (`02566f9`, 2026-09-22). The fork had it about six months earlier. In the fork it is selected per composer by the chip-profile CSV. Off by default in both. | **code** |
| 8580 filter cutoff with more bits (VICE bug 2098) | Ported (`b849befb`). | **code** |
| Accidental DC offset fix (#205) | Ported (`773b891a`). | **code** |

### 3.3 Analogue-model tuning without measurements

These changes alter the sound of every 6581 tune by default. None of them cites a hardware measurement. Some are reasonable modelling ideas; their default values are listening choices.

| Change | Default effect | Pros | Cons | Evidence |
|---|---|---|---|---|
| 6581 envelope-dependent voice DC ("drift") turned off | Removes the DC step that real 6581s produce on gate changes; the player comment says the upstream measurements are "doubtful" (`EZ/player.cpp:234-237`) | Fewer clicks | Removes a measured effect (reSID data) without a counter-measurement; `$D418` digi levels change | **code**, **commit** |
| New 6581 DC model with `waveDC`, `extInDC`, `voiceBias` knobs (default `waveDC = 0.5`) | The 0x380 waveform-DAC offset moves from the oscillator DAC into an envelope-scaled filter term, at half weight | Separates distinct DC sources and exposes chip spread | Defaults tuned by ear; digi loudness differs from upstream | **code** |
| External filter load 1 kΩ (`ExternalFilter.h:79`) | High-pass at about 15.9 Hz instead of upstream's 1.6 Hz (10 kΩ): −1.1 dB at 30 Hz, −2.1 dB at 20 Hz, DC steps decay 10× faster | Shorter volume-register thumps | Changes the bass of every tune; 1 kΩ is lower than a typical line input | **code** |
| 6581 filter output scaled by 0.92 with a compensating offset | Upstream derives 1.07 from the die resistor ratio and scales the voices instead (#139) | Same direction as upstream | Free parameter; see defect D5 | **code** |
| Filter-input bleed into the mixer: 6 % (6581) / 4 % (8580); muted voice 3 leaks 2 % | Always on (`Filter6581.h:370-416`) | Models a real effect | About 24× stronger than upstream's own unmerged experiment (`dev/filter_leak`, 0.25 % / 0.16 %); causes defect D4 | **code** |
| 6581 charge-leakage timings 16–43× slower ("R4-class"), including two fade intervals with no stated source | Floating-DAC hold and test-bit noise reset take much longer | Exposes the documented R3/R4 spread as a parameter | Default departs from upstream's measured R3 values; the fade intervals have no stated source | **code**, **commit** |
| VCR "saturation" blend and resonance floor | Off at default, set per composer | Lets a profile mimic weak or "broken" chips | Not a transistor model | **code** |
| Power-on and start-up sequence: fixed 500,200-event power-on delay, init handshake, 0.44 s post-init settle, init audio discarded, start-up declick for up to 15 s | Every render starts later than upstream's, and start-up thumps are suppressed | Deterministic start without clicks | The power-on constant was changed from 5000 to 5002 to stop one tune crashing (`6cc1e49b`); output timing no longer matches upstream or HVSC song lengths | **code**, **commit** |

### 3.4 Application layer (ultraSID features)

| Feature | Notes |
|---|---|
| `libsidplayEZ::Player` facade | Float block API `runEmulation(L, R, digi)`, about 20 live tuning setters, UTF-8 metadata. Each chip is still rendered to int16 first, so the float output has no extra precision. The mono mix sums chips without 1/√N scaling, so 2SID/3SID mono output can exceed ±1.0. |
| Chip profiles | The profile is chosen from the tune's **path** under `/MUSICIANS/` ("per author with the assumption they worked with the same machine their entire career", `EZ/player.cpp:213-215`). The CSV data is not in the repository. Emulator-composed tunes (GoatTracker, CheeseCutter, SidWizard, SidFactory, DefleMask), recognised by sidid, get a neutral profile. |
| Overrides, audio profiles, digi selector | Path-keyed start song, chip model and clock; stereo width and bass hints (applied by the host); digi visualisation mode. |
| sidid | A fast reimplementation of the SIDId signature matcher (`memchr` anchors, pair-keyed prefilter). |
| DigiCapture | An int8 visualisation side channel per chip, 21 modes. Does not affect audio. |
| Save states | Byte-exact snapshot of CPU, CIAs, VIC, MMU, event queue, SIDs and RAM. See defect D6. |
| PSID "4E" header | Non-standard WebSid format for more than three SIDs with per-chip panning. |
| IRQ cycle count | `getInterruptCycles()` reports play-routine cost, minus the PSID driver overhead. |

The consequence for reproducibility: libSidplayEZ's audible output is not a function of the tune bytes and the configuration alone. It also depends on the file path and on CSV and `sidid.cfg` data that the host supplies. This is intended for a curated player. It rules the EZ layer out for any use that needs reproducible renders across hosts.

### 3.5 Removed functionality

- The `sidplayfp` facade and the builder system. reSIDfp is the only engine; SIDLite, exSID and USBSID cannot be selected. The fork is therefore not source compatible with libsidplayfp clients.
- `SidConfig::samplingMethod` (no cheap linear-interpolation mode), `digiBoost` (8580 digis), `powerOnDelay`, the mixer volume.
- `mute()` and the runtime per-SID `filter()` switch.
- The MUS/STR loader, STILview, the song-length database, CPU debug output, all tests.

### 3.6 Defects found in the fork

These were found during the review. Each was confirmed in the code; D3, D4 and D6 were also reproduced by running code.

| # | Defect | Effect | Evidence |
|---|---|---|---|
| D1 | `dacLeakage` defaults to 0.01 (`SID.h:254`). Commit `6873d9b2` turned the value from an absolute leak level into a multiplier where "1.0 [is] realistic" but did not update the default. | DAC leakage is 1 % of upstream's on every tune. Small but universal. | **code** |
| D2 | The 6581 MDAC saturation (upstream #185) was ported only to the centring offset (`SID.h:335`), not to each oscillator DAC entry. | No saturation is applied to the waveform; the 6581 waveform DC shifts by about 3.6 % of full scale instead. The commit describing it as "DAC based distortion" does not match what the code does. | **code** |
| D3 | The init budget in `Player::initialise` is 10,000 × 100,000 scheduler events (`player.cpp:171-182`). The comment says "~10 emulated seconds". | A tune whose init routine never returns runs for about 935 emulated seconds (77.7 s of host time in a test with a crafted PSID whose init routine is `JMP *`) before loading fails. A hazard for batch tools. | **code**, **measured** |
| D4 | `sumFltResults` does not count the leak terms in `Nmix` (`Filter.h:108-117`). With all inputs routed to the filter and no filter mode selected, the code indexes the one-entry `mixer0` table with an index of about 4284. | Out-of-bounds read. It returns deterministic data from the next table, so it is silent. | **code**, **measured** |
| D5 | `filterOffset` (about 0.08 × 32767) is added to the 6581 mixer input on every cycle, including when no filter output is selected (`Filter6581.h:436`). It is also not scaled by the number of selected filter outputs. | The filter-on and filter-off paths render different audio for tunes that never use the filter (section 5.6). | **code**, **measured** |
| D6 | `SaveState::ioRam` restores only the stored difference runs and never resets RAM to the reference image first (`SaveState.cpp:281-297`). | Restoring into a player that has kept running leaves bytes stale that were changed after the save. A test measured up to 0.87 of full scale divergence on a 2SID tune. Restoring into a freshly loaded player works. | **code**, **measured** |
| D7 | GCC 13 build failure from the alias-declared unnamed enum (section 2). | Portability. | **measured** |

## 4. Is the fork current with upstream?

**Short answer.** The combined-waveform data is fully current, matching libresidfp v1.2.3 exactly. The C64 core and the PSID driver are current to about libsidplayfp 3.0.0-beta (April 2026) with three fixes missing. The analogue path deliberately follows its own model rather than upstream's. The fork does not track upstream in a mechanical sense; changes are re-implemented by hand when the author chooses to take them.

**Upstream fixes not in the fork** (**code**):

| Upstream change | Version | Impact on music |
|---|---|---|
| CIA serial port: reschedule the SDR interrupt when the direction changes mid-transfer (#268, `ed8956d9`) | 3.1.1 | Essentially none; backed by a VICE test program |
| KERNAL stub returns from every KERNAL jump-table entry (#224, `eae9cdd4`) | 3.0.0 | Rips that call KERNAL routines without a real KERNAL ROM crash in the fork; the fork only stubs SCNKEY |
| CIA TOD AM/PM flip on writing hour 12 (VICE bug #1988, `cace41db`) | 2.7.0 (Feb 2024) | None expected; the oldest gap |
| Voice-scaling rework that fixes the 6581 DC offset (`7a3c248`) | libresidfp 1.1.1 | The fork keeps its own 0.92 filter-gain approach |
| MDAC saturation on every oscillator DAC entry (#185) | 2.14.0 | See D2 |
| Unreleased on libresidfp `main`: output noise instead of table dither (#40, #52); 330 pF capacitor option (#50) | 1.3.0 (unreleased) | — |

**Upstream changes the fork had first.** Thread-based table building (8 months before upstream #92), no resampler cache (before #91), the 32-bit resampler buffer, runtime uCox, adjustable DAC leakage, the strong 6581 saw+pulse, and deterministic filter-table dither (section 6.1). The author also contributes upstream; the 8580 combined-waveform samplings in upstream came from him.

**libsidplayfp-wasm's own currency.** Its pins (libsidplayfp 3.0.2, libresidfp 1.1.2) are two and four releases behind the latest tags. Bumping them brings the refitted 6581 combined waveforms (the same tables the fork now uses), the 8580 DAC zero point, resampler reset fixes, the CIA #268 fix and three optional tunables (DAC leakage, 6581 waveform offset, DC-blocker resistance). Both of the wasm build's scripted patches apply unchanged. The source comparison found no performance-relevant code change between the pins; the 6 % difference measured between the two native builds matches their different build flags (section 5.3).

## 5. Performance measurements

### 5.1 Setup

| | |
|---|---|
| Machine | Intel Core i7-6700K (4 cores, 8 threads, 4.0 GHz, turbo 4.2 GHz), 48 GB RAM, Ubuntu 24.04.5 LTS with KDE, Linux 7.0.0-38, `powersave` governor (intel_pstate) |
| Load | The machine was in normal use (desktop, browsers, emulators, LLM tooling) during the runs. See 5.2 for how this was handled. |
| Compilers | clang 18.1.3, GCC 13.3.0, Node 24.11.0 |
| Output | 48 kHz, stereo, 30 s of audio per run, rendered as fast as possible |
| Repetitions | 4 per (tune, configuration), 400 runs in the main matrix and 120 in the filter-off supplement |
| HVSC | Release 83 |
| ROMs | KERNAL 901227-03, BASIC 901226-01, character ROM 901225-01, given to every engine |

**Configurations.** libSidplayEZ cannot be built with GCC 13 (section 2), so the main comparison uses clang 18 for both projects with the same flags (`-O3 -msse4.2`). GCC builds of upstream are included because they are what most Linux distributions ship.

| Label | What | Settings |
|---|---|---|
| **EZ** | libSidplayEZ `4c8664c8`, clang 18 `-O3 -msse4.2` | `libsidplayEZ::Player` with an empty shared configuration, so no chip profiles; filter template on |
| **EZ filter-off** | the same binary | `setTuneNumber(song, false)`, the template ultraSID uses for sub-tunes that never route a voice to the filter |
| **up 3.1.1 clang** | libsidplayfp 3.1.1 + libresidfp 1.2.3, clang 18 `-O3 -msse4.2` | `RESAMPLE_INTERPOLATE` (two-pass sinc, the same resampler design as EZ), configured like libsidplayfp-wasm's bindings |
| up 3.1.1 gcc -O3 | the same sources, GCC 13 `-O3 -msse4.2` | as above |
| up 3.1.1 gcc -O2 | the same sources, GCC 13 `-O2` | as above; close to a distribution build |
| up 3.1.1 interp. | the clang build | `INTERPOLATE` (linear interpolation, no sinc resampler) |
| up 3.0.2 clang | libsidplayfp 3.0.2 + libresidfp 1.1.2, clang 18 `-O3`, no SSE flag | the native counterpart of the WASM build |
| WASM reSIDfp | libsidplayfp-wasm 1.0.1 `dist/`, under Node 24 | binding defaults (`RESAMPLE_INTERPOLATE`) |
| SIDLite native / WASM SIDLite | upstream's SIDLite engine | — |

Note on SSE: libresidfp's `--with-simd=sse4` option does not reach the compiler, because its m4 macro restores `CXXFLAGS` after appending the flag. The SSE builds therefore pass `-msse4.2` in `CXXFLAGS` directly.

**Tunes.** Chosen to cover the cases that could change the cost: chip model, number of SIDs, multispeed, NTSC, RSID, sample playback at high write rates.

| Tune | Song | Type | Why it is included |
|---|---|---|---|
| Rob Hubbard – Commando | 1 | PSID, 6581, PAL, 1× | Classic single-speed tune; the author's own speed example |
| Jeroen Tel – Cybernoid II | 1 | PSID, 6581, 1× | Dense, uses the filter |
| Laxity – A Trace of Space | 1 | PSID, 6581, 1× | Modern player |
| Jammer – Ad Astra | 1 | PSID, **8580**, 1× | 8580 path |
| Martin Galway – Wizball | 4 | PSID, 6581, **CIA multispeed** (timer 4388 ≈ 4.5×) | Multispeed |
| Russell Lieblich – Master of the Lamps | 1 | **RSID, NTSC** | NTSC clock, own interrupt handling |
| Martin Galway – Arkanoid | 1 | RSID, 6581, sample playback | Digi |
| Mahoney – Storebror | 1 | RSID, 6581, **8-bit digi**, CIA timer 76 cycles (≈ 13 kHz) | Extreme register-write rate |
| A-Man – Phat Frog | 1 | **2SID**, 8580 | Two chips |
| Gaetano Chiummo – A Walk in the Countryside | 1 | **3SID**, 8580 | Three chips |

**Metrics.** For each run the harness measures the render loop only:
- **Instructions**: user-space retired instructions from a `perf_event_open` hardware counter. This is the primary metric, because it does not depend on other processes, the CPU clock or SMT contention.
- **CPU time**: user plus system time of the process during the render loop. This is what a user pays, but it is affected by background load.
- **Cycles**: user-space core cycles.
- **Init time**: tune load and setup (table building, power-on emulation, init routine), reported separately.

For the WASM builds, instructions and cycles are process totals from `perf stat` minus an init-only run of the same tune. They include JIT work during the render and are less precise than the native in-process counters.

### 5.2 Handling background CPU load

The machine was busy during the measurements. The analysis treats this as a measurement problem to quantify, not to ignore.

- **Background load was recorded for every run.** `bgBusyCores` is the number of logical CPUs that were busy with other work during the run: the busy time from `/proc/stat` minus the benchmark's own CPU time, divided by the wall time. The median was about 1.5 busy cores out of 8, with bursts up to 7.4. The number of times the benchmark was preempted was also recorded.
- **Instruction counts are immune to it.** Across the four repetitions, native instruction counts differed by less than 0.0001 %. All conclusions about relative cost rest on instruction counts first.
- **CPU time is affected, and the size of the effect was measured.** CPU-time deviation from the per-cell median correlates with background load (Spearman ρ = 0.80); each additional busy background core added about 8.6 % CPU time, mainly through SMT and cache contention. The median deviation was 5.1 %, but the 90th percentile was 54 %.
- **Configurations were paired and randomised.** Each (tune, repetition) block ran all ten configurations back to back in a random order, and the CPU-time ratios against the baseline are computed inside each block. Load that changes more slowly than a block (about one minute) cancels out of the ratio.
- **Quiet-only check.** Recomputing the headline CPU-time ratios from only the runs with below-median background load gives the same results to within 0.03 (table in 5.3).
- **Effective clock.** Cycles divided by CPU time was 4.18–4.19 GHz in every native configuration, so the CPU ran at turbo frequency throughout and frequency scaling did not bias one configuration against another.

The absolute CPU times in this section are medians over four runs on a loaded machine. On an idle machine they would be somewhat lower; the minimum over the four runs is given in brackets in 5.4 as an estimate. The ratios between configurations are robust.

### 5.3 Headline: relative cost

Geometric mean over the ten tunes, relative to upstream 3.1.1 built with clang 18 `-O3 -msse4.2` (lower is faster):

| Configuration | Instructions | CPU time (paired) | CPU time, quiet runs only |
|---|---|---|---|
| **EZ** | **0.68** | **0.67** | **0.67** |
| EZ filter-off (supplement, paired against the same baseline) | 0.52 | 0.47 | 0.47 |
| up 3.1.1 clang `-O3 -msse4.2` (baseline) | 1.00 | 1.00 | 1.00 |
| up 3.1.1 GCC `-O3 -msse4.2` | 0.94 | 0.91 | 0.90 |
| up 3.1.1 GCC `-O2` | 1.09 | 1.02 | 1.00 |
| up 3.1.1 `INTERPOLATE` | 0.90 | 0.89 | 0.89 |
| up 3.0.2 clang `-O3` (no SSE flag) | 1.06 | 1.08 | 1.09 |
| WASM reSIDfp | 1.97 | 2.00 | 2.00 |
| SIDLite native | 0.13 | 0.14 | 0.15 |
| WASM SIDLite | 0.28 | 0.34 | 0.35 |

What this means:

- **libSidplayEZ is about one third cheaper than upstream** built with the same compiler and flags, on every tune: 0.67 to 0.71 of upstream's instructions. Against the fastest upstream build measured (GCC `-O3 -msse4.2`) it is about 0.72 in instructions and 0.74 in CPU time. Against a distribution-style GCC `-O2` build it is about 0.62 and 0.66.
- **`-O3` gives libSidplayEZ nothing over `-O2`** (instruction counts within 0.01 %), because the hot path is already forced inline with `always_inline`.
- **The resampler is not where the cost is.** Upstream's cheaper linear-interpolation mode saves only 10 %. Most of the cost is the per-cycle emulation of the oscillators, envelopes and the filter.
- **The WASM build costs about 1.85 times its native counterpart** (3.0.2, `-O3`, no SSE): 1.86 in instructions and 1.85 in CPU time. Compared with libSidplayEZ, it needs about 3 times the CPU time.
- **The two upstream versions cost the same.** The 6 % difference between the 3.0.2 and 3.1.1 builds matches the missing `-msse4.2` flag on the 3.0.2 build, not a code change. The source comparison found no performance-relevant change between libresidfp 1.1.2 and 1.2.3.
- **SIDLite is in a different class**: about 7 times cheaper than reSIDfp natively, and still about 2 times cheaper than libSidplayEZ when running as WASM. It is a much simpler model; its sound is not compared here.

### 5.4 Per-tune results

**Instructions per second of audio, millions** (median of 4; native counts vary by less than 0.0001 % between runs):

| Tune | EZ | EZ filter-off | up 3.1.1 clang | up 3.1.1 gcc -O3 | up 3.1.1 gcc -O2 | up 3.1.1 interp. | up 3.0.2 clang | WASM reSIDfp | SIDLite native | WASM SIDLite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 587 | 439 | 875 | 822 | 945 | 789 | 928 | 1,725 | 123 | 260 |
| Cybernoid II | 592 | 443 | 865 | 818 | 941 | 780 | 921 | 1,703 | 123 | 261 |
| A Trace of Space | 583 | 434 | 856 | 804 | 927 | 771 | 909 | 1,685 | 122 | 259 |
| Ad Astra (8580) | 532 | 438 | 783 | 736 | 859 | 697 | 835 | 1,539 | 121 | 258 |
| Wizball #4 (multispeed) | 579 | 430 | 850 | 800 | 923 | 765 | 902 | 1,679 | 121 | 260 |
| Master of the Lamps (NTSC RSID) | 600 | 446 | 870 | 824 | 950 | 779 | 923 | 1,703 | 114 | 258 |
| Arkanoid (digi) | 587 | 438 | 871 | 819 | 942 | 786 | 923 | 1,727 | 125 | 270 |
| Storebror (8-bit digi) | 592 | 443 | 837 | 789 | 913 | 751 | 888 | 1,668 | 144 | 302 |
| Phat Frog (2SID) | 984 | 797 | 1,473 | 1,369 | 1,611 | 1,303 | 1,578 | 2,863 | 157 | 307 |
| Countryside (3SID) | 1,426 | 1,145 | 2,141 | 1,970 | 2,323 | 1,884 | 2,295 | 4,190 | 185 | 344 |

**CPU load for real-time playback, % of one core** (render CPU time divided by audio time; median of 4, minimum in brackets):

| Tune | EZ | EZ filter-off | up 3.1.1 clang | up 3.1.1 gcc -O3 | up 3.1.1 gcc -O2 | up 3.1.1 interp. | up 3.0.2 clang | WASM reSIDfp | SIDLite native | WASM SIDLite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 5.7 (5.5) | 4.1 (4.0) | 12.1 (8.5) | 10.3 (7.9) | 11.7 (8.8) | 10.9 (7.9) | 9.9 (9.2) | 24.3 (18.4) | 1.4 (1.4) | 4.1 (3.2) |
| Cybernoid II | 7.0 (6.5) | 4.2 (4.1) | 9.4 (9.3) | 9.4 (8.5) | 9.6 (9.4) | 8.9 (8.7) | 11.0 (10.4) | 19.2 (18.3) | 1.4 (1.4) | 4.1 (3.4) |
| A Trace of Space | 6.1 (5.8) | 4.3 (4.0) | 9.7 (8.9) | 8.5 (8.3) | 9.8 (8.8) | 8.6 (8.2) | 10.1 (9.9) | 18.8 (17.8) | 1.5 (1.3) | 3.3 (3.2) |
| Ad Astra (8580) | 5.5 (5.1) | 3.9 (3.9) | 7.6 (7.1) | 6.8 (6.5) | 7.8 (7.2) | 6.9 (6.5) | 8.6 (8.1) | 15.4 (14.6) | 1.5 (1.3) | 3.3 (3.1) |
| Wizball #4 | 6.8 (6.5) | 4.2 (4.1) | 10.4 (9.8) | 9.0 (8.8) | 10.1 (9.7) | 8.8 (8.7) | 10.9 (10.4) | 19.0 (18.2) | 1.5 (1.4) | 3.5 (3.3) |
| Master of the Lamps | 7.5 (7.2) | 4.2 (4.1) | 9.9 (9.8) | 9.7 (8.9) | 10.5 (9.7) | 9.1 (8.4) | 10.5 (10.1) | 19.6 (18.4) | 1.4 (1.3) | 3.5 (3.4) |
| Arkanoid | 6.1 (5.7) | 4.3 (4.2) | 9.5 (8.8) | 8.6 (8.0) | 9.6 (8.7) | 8.3 (7.6) | 10.0 (9.6) | 19.7 (18.3) | 1.7 (1.6) | 4.2 (3.8) |
| Storebror | 7.2 (6.8) | 4.6 (4.6) | 10.2 (9.7) | 9.1 (8.7) | 10.1 (9.5) | 9.2 (8.4) | 10.8 (10.1) | 20.4 (19.6) | 1.9 (1.7) | 5.1 (4.7) |
| Phat Frog (2SID) | 10.1 (9.2) | 7.1 (6.9) | 14.0 (13.9) | 12.1 (12.0) | 18.6 (13.9) | 12.3 (11.8) | 15.8 (15.1) | 29.4 (27.1) | 1.7 (1.6) | 3.8 (3.5) |
| Countryside (3SID) | 13.0 (12.7) | 10.1 (9.7) | 19.4 (19.0) | 18.1 (16.4) | 19.0 (18.9) | 17.1 (16.1) | 21.5 (21.3) | 39.0 (38.2) | 1.9 (1.8) | 3.8 (3.7) |

**Render speed, multiples of real time** (audio seconds per CPU second, median of 4):

| Tune | EZ | EZ filter-off | up 3.1.1 clang | up 3.1.1 gcc -O3 | up 3.1.1 gcc -O2 | up 3.1.1 interp. | up 3.0.2 clang | WASM reSIDfp | SIDLite native | WASM SIDLite |
|---|---|---|---|---|---|---|---|---|---|---|
| Commando | 17.6 | 24.6 | 8.3 | 9.7 | 8.6 | 9.2 | 10.1 | 4.1 | 69.2 | 24.3 |
| Cybernoid II | 14.2 | 23.7 | 10.6 | 10.7 | 10.4 | 11.2 | 9.1 | 5.2 | 71.8 | 24.5 |
| A Trace of Space | 16.4 | 23.5 | 10.4 | 11.8 | 10.2 | 11.7 | 9.9 | 5.3 | 66.4 | 29.9 |
| Ad Astra (8580) | 18.3 | 25.4 | 13.1 | 14.7 | 12.8 | 14.5 | 11.6 | 6.5 | 67.8 | 30.6 |
| Wizball #4 | 14.8 | 23.9 | 9.7 | 11.2 | 9.9 | 11.4 | 9.2 | 5.3 | 66.9 | 28.5 |
| Master of the Lamps | 13.4 | 23.5 | 10.1 | 10.4 | 9.5 | 11.0 | 9.6 | 5.1 | 73.8 | 28.2 |
| Arkanoid | 16.4 | 23.3 | 10.5 | 11.7 | 10.5 | 12.1 | 10.0 | 5.1 | 58.6 | 24.1 |
| Storebror | 13.9 | 21.8 | 9.8 | 11.0 | 9.9 | 10.9 | 9.3 | 4.9 | 53.8 | 19.5 |
| Phat Frog (2SID) | 9.9 | 14.1 | 7.2 | 8.3 | 5.4 | 8.1 | 6.3 | 3.4 | 58.6 | 26.1 |
| Countryside (3SID) | 7.7 | 9.9 | 5.2 | 5.5 | 5.3 | 5.9 | 4.6 | 2.6 | 52.0 | 26.4 |

The CPU-time tables carry the noise described in 5.2. For example, upstream's Commando median (12.1 %) is above its other single-SID tunes, while its minimum (8.5 %) and its instruction count are in line with them. Use the instruction table for comparisons between tunes and configurations.

### 5.5 How tune complexity affects cost

- **Musical complexity barely matters.** The seven single-SID 6581 tunes cost within 4 % of each other in libSidplayEZ and within 5 % in upstream. A classic single-speed tune, a 4.5× multispeed tune, an NTSC RSID and a 13 kHz 8-bit sample player cost the same. reSIDfp emulates every chip cycle whether or not anything changes, and the 6510, CIA and VIC-II emulation is a small share of the total: in the profile of Commando (5.8) the 6510, VIC-II and memory-bank functions together account for roughly 10–15 % of samples.
- **The chip model matters a little.** The 8580 tune is about 9–10 % cheaper than the 6581 tunes in every reSIDfp build; the 6581 filter model is more expensive.
- **The number of SIDs matters most.** All multi-SID tunes here use 8580s, so they are compared with the single-SID 8580 tune: the 2SID tune costs 1.85× and the 3SID tune 2.68× in libSidplayEZ, and 1.88× and 2.73× in upstream. The C64 emulation is shared, so each extra chip costs a little less than the first.
- **SIDLite** scales differently: its cost per chip is small enough that the C64 emulation dominates, so a 3SID tune costs only 1.5× a single-SID tune.

### 5.6 The filter-off path

ultraSID renders a sub-tune with the filter template switched off when an offline scan (`Tools/sid_scanner` in ultraSID) found that no voice is ever routed to the filter (`$D417 & 7` is zero). The author reports Commando at "33× real time" against "20×" for filtered Hubbard tunes on his machine.

**Speed (measured).** The filter-off template executes 0.75 of the filter-on instructions and takes 0.69 of the CPU time, a throughput gain of 1.3–1.6× depending on the tune (Commando: 24.6× against 17.6× real time on this machine). The author's commit message (`eeb8fc68`) says "~50 % faster", and his forum figures imply about 1.65×. The direction and size agree; absolute speeds cannot be compared across machines.

**Output (measured, `tools/benchmark/compare-filter.py`).** The filter-off render is not identical to the filter-on render, even for tunes that never route a voice to the filter and never select a filter mode:

| Tune | Routing bits ever set | Filter-off against filter-on |
|---|---|---|
| Commando | none | differs; best-fit gain 0.998, residual −29.0 dB relative to the signal |
| Monty on the Run | none | differs; best-fit gain 0.970, residual −36.7 dB |

The cause is defect D5: the filter-on path adds `filterOffset` to the 6581 mixer input on every cycle, also when no filter output is selected, and the 6581 mixer table is non-linear, so the constant shifts its operating point. The 8580 filter has no such offset. Which of the two renders is closer to a real 6581 is not established; the offset is a compensation for the 0.92 filter-output scaling, so it arguably belongs only to the filter-on case with a filter output selected.

For tunes that do use the filter (Wizball, Cybernoid II, Ad Astra), the filter-off render is simply different music (residual −1 to +4 dB relative to the signal); ultraSID avoids this by re-rendering when its scan sees a routing bit. The filter-off template saved 25 % of instructions on the 6581 tunes and 18 % on the 8580 tune.

### 5.7 Initialisation and memory

| | EZ | EZ filter-off | up 3.1.1 clang | WASM reSIDfp | SIDLite native | WASM SIDLite |
|---|---|---|---|---|---|---|
| Init CPU time, single-SID tunes (median, ms) | 582 | 511 | 675 | 749 | 3 | 33 |
| Init wall time, single-SID tunes (median, ms) | 272 | 196 | 266 | 712 | 3 | 19 |
| Peak RSS of the process (MB) | 25.6 | 25.6 | 25.4 | 88.9 | 12.6 | 67.2 |

Init is dominated by building the filter tables, which both native projects do on several threads; that is why CPU time is about twice the wall time. The single-threaded WASM build pays the full CPU cost in wall time. The WASM RSS includes Node's own baseline of about 50 MB. libSidplayEZ's init includes about 3.5 s of emulated power-on time and 0.44 s of post-init settling (section 3.3); that emulation runs without the CPU and is cheap compared with the table build.

### 5.8 Where the saving comes from

A sampling profile of Commando (`perf record -e cycles:u`) shows the structural difference (whole process, including init):

| Upstream 3.1.1 (clang) | Share | libSidplayEZ | Share |
|---|---|---|---|
| `Integrator6581::solve` (out-of-line call) | 19.2 % | `SID<Filter6581<true>>::clock` per-cycle lambda (waveforms, envelopes, filter, integrators, external filter, all inlined) | 48.9 % |
| `Filter::clock` | 11.3 % | `sidemuSpec<Filter6581<true>>::clock` (catch-up loop) | 12.4 % |
| `Filter6581::getNormalizedMixerVoice` (virtual) | 9.8 % | `SincResampler::convolveAVX2` | 5.6 % |
| `OpAmp::solve` (table build) | 7.9 % | `Spline::evaluate`, `build*Table` (table build) | 16.7 % |
| `SID::clock` | 7.7 % | 6510 event dispatch | 3.6 % |
| `WaveformGenerator::output` | 7.2 % | VIC-II (`MOS656X::event`, `clockPAL`) | 4.2 % |
| `SincResampler::fir` + `input` | 7.3 % | | |

In upstream, the filter integrator, the filter clock and the mixer-voice normalisation are separate calls, one of them virtual, made several times per emulated cycle. In libSidplayEZ the templates let the compiler inline the whole per-cycle path into one function, and the integrator itself does less work per call (P4). The resampler costs about the same in both. This is consistent with the author's description and with the commit history in section 3.1.

## 6. Recommendations for libsidplayfp-wasm

libsidplayfp-wasm's policy is that the audio path is upstream's own, unchanged, with native differential parity against upstream as the authority, and only minimal build patches recorded in `MODIFICATIONS.md`. Its consumers (SIDFlow) need output that depends only on the tune bytes and the configuration. The build is single-threaded Emscripten at `-O3` without WebAssembly SIMD. The recommendations below are judged against those constraints.

Verdicts: **Adopt** (do it in libsidplayfp-wasm), **Upstream first** (propose to libsidplayfp/libresidfp and take it only through a version bump), **Consider** (optional, with conditions), **Reject**.

### 6.1 A determinism defect in the shipped WASM build

This was found by comparing the fork's dither fix with the wasm pins. It affects libsidplayfp-wasm today, independently of anything in libSidplayEZ.

- **Mechanism (code).** In libresidfp v1.1.2 and v1.2.3, `FilterModelConfig` is a process-wide singleton per chip model. Its `Randomnoise` member has a `mutable int index` (`src/FilterModelConfig.h:80-94`) that advances on every call to `getNoise()`. `getNormalizedVoice()` calls it through `getNormalizedValue()` (`FilterModelConfig.h:297-315`) for every voice on every emulated cycle. The index therefore carries over from one render to the next within a process, and a WASM module instance is one process.
- **Measurement (measured).** Rendering Commando for 3 s at 48 kHz twice with the shipped `dist/libsidplayfp.wasm`, each time with a new `SidPlayerContext`:

  | Comparison | Differing samples | Largest difference |
  |---|---|---|
  | Second render against first render, same module instance | 50,918 of 289,664 (17.6 %) | 3 LSB |
  | Render in a fresh module instance against first render | 0 | 0 |

  A separate test with `test/fixtures/test-tone-c4.sid` gave 28 % differing samples, up to 5 LSB.
- **Why the existing test passes.** The repository's repeat-render test passes `locateFile`, which makes `loadLibsidplayfp` treat the load as non-default and create a fresh module each time. The default path (`loadLibsidplayfp()` without options, and `SidAudioEngine`) shares one cached module.
- **Second consequence.** In native threaded upstream builds, the same index is advanced concurrently by 4–6 table-builder threads, which is a data race: twelve native table builds gave twelve different table hashes. The benchmark data in section 5 confirms it independently. Each run is a new process, and the RMS of the rendered audio (6 decimal places) changed between the four repetitions on 9 or 10 of the 10 tunes for every native upstream reSIDfp build. It never changed for libSidplayEZ, for native SIDLite, or for the WASM builds, which each started a fresh module. The native parity reference built by `scripts/build-native-reference.sh` is therefore not bit-reproducible from run to run, and its dither values also come from libstdc++'s `minstd_rand0` while the WASM build uses libc++'s `minstd_rand`. The comment in `scripts/native-parity.mjs` that attributes the native/WASM floor to 1-ULP libm differences is incomplete.
- **The fork fixed this** in `006bd06d` ("Made the filter-dither deterministic so we can run exactness tests"): a fixed LCG table, a fixed start offset per builder, and no dither at run time. Upstream `main` (unreleased libresidfp 1.3.0) removes the dither too, but adds deliberate output noise whose state `Resampler::reset()` does not clear.

### 6.2 Verdicts

| # | Candidate | Verdict | Reason |
|---|---|---|---|
| 1 | Bump pins to libsidplayfp 3.1.1 / libresidfp 1.2.3 | **Adopt** | No new patches: the files the build patches (`FilterModelConfig*.cpp`, `sidemu.cpp`) are unchanged between the tags. Brings the 6581 combined-waveform refit (the only data-backed accuracy change the fork has, which it took from upstream), CIA #268, resampler reset fixes. No performance change (section 5.3). Regenerate goldens after native parity is green. |
| 2 | Same-module repeat-render test, through the cached default module and through `SidAudioEngine` | **Adopt** | It fails on the current pins, which is the correct signal for defect 6.1. |
| 3 | Document that bit-exact output needs a fresh module (or offer a non-cached loader) | **Adopt** | Do not patch the dither locally; that changes the audio path. |
| 4 | Deterministic table dither, no run-time dither (the fork's `006bd06d` idea) | **Upstream first** | Ask for a `stable/1.2` backport of #40 without the 1.3 output noise, or with the noise optional. |
| 5 | Build the native parity reference with the same inline-thread shim | **Consider** | Makes the reference run-to-run deterministic. Update the `native-parity.mjs` comment either way. |
| 6 | Build only the selected chip model's filter tables | **Upstream first** | In libresidfp, every `SID` constructs both filters and so builds both table sets (about 2.3 G instructions and 21 MB, against 1.1 G and 11 MB for one model, measured at the reSIDfp level). In single-threaded WASM that is load latency and heap growth. A small change in upstream `SID.cpp`. libSidplayEZ itself does not realise this saving, because its `Player` pre-builds both sets. |
| 7 | Integrator precision: 64-bit multiply then shift, cached snake factor, precomputed `uint16` I<sub>ds</sub> table | **Upstream first** | Faster and more precise, removes a near-overflow in the 8580 path; changes output, so it must come from upstream (with rounding, not the fork's truncation). |
| 8 | Templated `SID<FLT>`, devirtualised filter and CPU bus, `always_inline` | **Reject** locally | A rewrite of the audio path, which the parity policy rules out, and four SID instantiations would grow the `.wasm`. The saving is real (section 5); the route is upstream, piece by piece, with a benchmark. |
| 9 | SSE4.1/AVX2/NEON resampler kernels | **Reject** | Do not apply to WebAssembly. |
| 10 | Build with `-msimd128` | **Consider** | Lets clang auto-vectorise upstream's integer convolution loop without source changes; output stays bit-exact. Measure speed and size first, and confirm all target runtimes support WebAssembly SIMD. |
| 11 | Filter-off template | **Reject** | Section 5.6: it saves about 27 % but is not output-identical in the fork, and it needs a prior scan of every sub-tune. |
| 12 | Expose upstream's new `dacLeakage`, `offset6581`, `dcbRes` tunables in `setFilterConfig`, defaults unchanged | **Consider** | Gives the useful part of the fork's knob surface with upstream semantics, through upstream API, after item 1. |
| 13 | Strong 6581 saw+pulse | **Upstream first** | Already on upstream `main` (`enableStrongPS`, since 1.3). Expose it after a 1.3 pin, default off. |
| 14 | The fork's 6581 analogue tuning (DC model, drift off, 0.92 gain, leakage terms, R4 timings, VCR saturation, resonance floor) and its 1 kΩ external filter | **Reject** | No measurements, one causes an out-of-bounds read (D4), all break parity. Upstream's `dev/filter_leak` branch is the place to follow leakage work. |
| 15 | Per-composer chip profiles, path-keyed overrides, audio profiles | **Reject** | Output would depend on the file path and on data that is not distributed. SIDFlow can curate in JavaScript on top of upstream tunables if it wants to. |
| 16 | Start-up sequence: fixed power-on constant, init handshake, settle, discarded init audio, declick | **Reject** | Changes start timing against upstream and HVSC song lengths. The bindings already pin `powerOnDelay`, which is deterministic within upstream semantics. |
| 17 | `ldx #0 / ldy #0` before init in the PSID driver | **Upstream first** | Fixes three named HVSC tunes, deterministic, but changes the driver binary. |
| 18 | Reset the MMU open-bus PRNG seed on reset (a defect shared by upstream and the fork) | **Upstream first** | Until then, use one `SidPlayerContext` per render. |
| 19 | Save states | **Upstream first** for the core | The fork's version has defect D6, no tune identity check and a native-endian format, and would need friend access across upstream classes. |
| 20 | Float API, unscaled mono sum, PSID 4E | **Reject** | No precision gain (each chip is int16 first); 4E is not an HVSC format. |
| 21 | `MODIFICATIONS.md` item 3 (pthread `sed`) | **Adopt** (documentation) | `AX_PTHREAD` is non-fatal upstream since 3.0.1, so the guarded `sed` is a no-op at both the current and the latest pin. |

### 6.3 Basing libsidplayfp-wasm on this fork instead of upstream

This was evaluated for libsidplayfp-wasm as it is used in C64 Commander, a GPL-3.0-or-later Capacitor app (Android, iOS, web). C64 Commander bundles both the reSIDfp and the SIDLite WASM builds. It falls back to SIDLite on devices that cannot render reSIDfp in real time, so a faster reSIDfp would matter there. The decision was **not to rebase**. The findings behind it:

**Artifact size (measured).** `tools/benchmark/wasm/build.sh` compiles the fork with the libsidplayfp-wasm release toolchain and flags (Emscripten 3.1.74, `-O3`, `-fwasm-exceptions`, no pthreads) and a minimal binding:

| Artifact | `.wasm` | gzip -9 |
|---|---|---|
| libsidplayfp-wasm 1.0.1, reSIDfp, full binding | 360,266 bytes | 145,096 bytes |
| libSidplayEZ, minimal binding (load, select song, render) | 436,596 bytes | 143,673 bytes |
| libsidplayfp-wasm 1.0.1, SIDLite | 319,906 bytes | — |

The fork's binary is 21 % larger uncompressed, but compresses to the same size. The fork has no SIDLite, so the SIDLite build would still have to come from upstream. The bundle would then hold two different libraries instead of two builds of one. WASM speed was not measured.

**Patching.**
- The three `std::thread` uses (`player.cpp`, `FilterModelConfig6581.cpp`, `FilterModelConfig8580.cpp`) must be replaced by an inline shim. They are direct calls, so the existing `apply-thread-guards.py`, which retargets upstream's `sidThread` alias, does not apply.
- `bindings.cpp` would need a rewrite. The fork has no `sidplayfp` facade, builders, `mute()`, `filter()`, int16 mix or SID write-trace hook. The public JS API of the package would change.
- No upstream release exists to pin, verify against, or diff against. Upstream fixes reach the fork only by hand-porting.

**Licensing.**
- Both projects are GPL-2.0-or-later, so either is compatible with a GPL-3.0-or-later host. The kind of obligation does not change: the corresponding source must be offered, and the host is distributed under the GPL.
- What changes is the paperwork. Most of the fork's modified files carry no GPL §2(a) change notice, and 21 files (most of `src/EZ/`, `SaveState.*`, `DigiMode.h`, `MahoneyLevels.h`) have no licence header. A distributor would have to record the modifications themselves, in `MODIFICATIONS.md` and `THIRD-PARTY-NOTICES.md`, with Michael Hartmann's copyright.
- `MahoneyLevels.h` embeds measurement tables from a third party without a licence statement.
- The chip-profile, override and digi CSV data and `sidid.cfg` that give ultraSID its sound are not part of the fork. Using them would mean taking data with its own provenance from the ultraSID project.

**Bottom line for libsidplayfp-wasm.** Bump the pins, add the same-module determinism test, and document the module-instance rule. Send upstream the dither backport, the single-model table build, the integrator changes and the open-bus seed reset. Evaluate `-msimd128` as a build flag. Nothing from the fork's analogue tuning, start-up handling or API belongs in libsidplayfp-wasm. If any fork code is ever copied, it needs a dated entry in `MODIFICATIONS.md`, in-file change notices with Michael Hartmann's copyright, and a `THIRD-PARTY-NOTICES.md` entry: most of the fork's modified files carry no GPL §2(a) change notice, and 21 files have no licence header.

## 7. Limitations

- **One machine, one micro-architecture.** All measurements are from an Intel Skylake desktop CPU with AVX2. Relative costs on other CPUs (Apple Silicon with NEON, AMD Zen, older x86 without AVX2) were not measured. libSidplayEZ's resampler kernels differ per architecture; the profile in 5.8 suggests the resampler is only about 6 % of the cost, so the headline ratio should not move much.
- **Loaded machine.** Absolute CPU times are inflated by background load and SMT contention. Section 5.2 quantifies this; the conclusions rest on instruction counts and paired ratios, which are not affected.
- **Ten tunes.** They were chosen to cover the cost-relevant dimensions (chip model, number of SIDs, multispeed, NTSC, RSID, sample playback). The result that musical complexity barely changes the cost makes a larger sample unlikely to change the ratios, but tunes with very unusual behaviour (for example heavy use of illegal opcodes or VIC-II tricks) were not tested.
- **Defaults, not profiles.** libSidplayEZ was measured with an empty shared configuration. Chip profiles change filter parameters and table contents, but not the code path, so they are not expected to change the cost. ultraSID itself was not measured.
- **The WASM numbers are for Node 24** (V8). Browsers use the same engine family, but JIT tiering and memory limits differ. The WASM instruction counts include JIT work and the JavaScript harness loop.
- **No hardware reference.** Accuracy statements compare code with upstream's documented measurements. Whether libSidplayEZ's tuned 6581 sounds closer to or further from a particular real chip was not tested and cannot be decided from code.
- **Sound quality was not compared.** The RMS values recorded by the harness differ between libSidplayEZ and upstream (for example Commando 0.109 against 0.146) because of the different analogue model and output scaling. That is expected and is not a measure of quality.
- **Some findings were reproduced only once.** D3, D4 and D6 and the 12-build table-hash test were reproduced with small purpose-built programs during the review; they are confirmed in the code, but the programs are not part of `tools/benchmark/`.

## 8. Reproducing the measurements

The tooling is in [`tools/benchmark/`](../tools/benchmark/), described in its README. It lives outside `src/` and modifies no upstream file, so it does not interfere with merging upstream libSidplayEZ changes.

```bash
tools/benchmark/build.sh                       # builds libSidplayEZ and the upstream variants into tools/benchmark/.work
export HVSC=~/C64Music ROMS=~/roms WASM_DIST=~/libsidplayfp-wasm/dist
python3 tools/benchmark/run.py                 # main matrix
SUPP=1 OUT=tools/benchmark/.work/results-supp.jsonl python3 tools/benchmark/run.py
python3 tools/benchmark/analyze.py tools/benchmark/.work/results.jsonl
python3 tools/benchmark/compare-filter.py "$HVSC/MUSICIANS/H/Hubbard_Rob/Commando.sid:1"
```

The raw results of the runs reported here are in [`docs/data/2026-10-10/`](data/2026-10-10/).
