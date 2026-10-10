#!/usr/bin/env bash
#
# Builds the benchmark binaries:
#   - libSidplayEZ from this repository's src/ (clang, C++23), at -O3 and -O2, both -msse4.2
#   - upstream libsidplayfp + libresidfp at pinned tags in several compiler/flag variants
#
# Everything is written below $WORK (default: tools/benchmark/.work, git-ignored).
# Binaries land in $WORK/bin. Re-running rebuilds only what is missing.
#
# Requirements: clang++-18 (or $EZ_CXX), g++, git, autoconf/automake/libtool, pkg-config, xa (xa65).
#
# Notes on the variants:
#   * libSidplayEZ has no build system of its own; consumers compile src/ directly. It needs
#     C++23 (std::string::contains) and does not link with GCC 13: the alias-declared unnamed
#     enum reSIDfp::CombinedWaveforms (src/sidplayfp/residfp/SID.h) gets a TU-local mangled
#     name under GCC, which leaves set6581CombinedWaveforms() unresolved. Clang links it.
#   * libresidfp's `--with-simd=sse4` does not reach the compiler: SID_X86_SIMD_SUPPORTS
#     (m4/sid_x86_simd_supports.m4) appends -msse4 to a CXXFLAGS value that it restores
#     afterwards. The SSE variants below therefore pass -msse4.2 in CXXFLAGS directly.

set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "${HERE}/../.." && pwd)
WORK=${WORK:-${HERE}/.work}
EZ_CXX=${EZ_CXX:-clang++-18}
JOBS=${JOBS:-4}

LIBSIDPLAYFP_LATEST=${LIBSIDPLAYFP_LATEST:-v3.1.1}
LIBRESIDFP_LATEST=${LIBRESIDFP_LATEST:-v1.2.3}
# The refs libsidplayfp-wasm 1.0.1 is built from (its upstream.json)
LIBSIDPLAYFP_WASM=${LIBSIDPLAYFP_WASM:-v3.0.2}
LIBRESIDFP_WASM=${LIBRESIDFP_WASM:-v1.1.2}

mkdir -p "${WORK}/src" "${WORK}/bin" "${WORK}/prefix" "${WORK}/build"

clone() {
    local name=$1 url=$2
    [[ -d "${WORK}/src/${name}" ]] || git clone -q --recurse-submodules "${url}" "${WORK}/src/${name}"
}

# build_upstream <name> <libsidplayfp ref> <libresidfp ref> <CC> <CXX> <CXXFLAGS>
build_upstream() {
    local name=$1 sref=$2 rref=$3 cc=$4 cxx=$5 flags=$6
    local P="${WORK}/prefix/${name}" W="${WORK}/build/${name}"
    if [[ -f "${P}/lib/libsidplayfp.a" ]]; then
        echo "upstream ${name}: already built"
    else
        echo "upstream ${name}: libsidplayfp ${sref} + libresidfp ${rref}, ${cxx} ${flags}"
        rm -rf "${W}" "${P}"
        mkdir -p "${W}"
        git clone -q "${WORK}/src/libresidfp" "${W}/libresidfp"
        git -C "${W}/libresidfp" checkout -q "${rref}"
        git clone -q "${WORK}/src/libsidplayfp" "${W}/libsidplayfp"
        git -C "${W}/libsidplayfp" checkout -q "${sref}"
        # autoreconf needs the m4 directories of the exsid/usbsid driver submodules
        git -C "${W}/libsidplayfp" submodule update -q --init --recursive
        (
            cd "${W}/libresidfp"
            autoreconf -fi >/dev/null
            CC=${cc} CXX=${cxx} ./configure --prefix="${P}" --disable-shared --enable-static --disable-tests \
                --disable-dependency-tracking CXXFLAGS="${flags}" >/dev/null
            make -j"${JOBS}" >/dev/null
            make install >/dev/null
        )
        (
            cd "${W}/libsidplayfp"
            autoreconf -fi >/dev/null
            CC=${cc} CXX=${cxx} PKG_CONFIG_PATH="${P}/lib/pkgconfig" ./configure --prefix="${P}" \
                --disable-shared --enable-static --without-exsid --without-usbsid --disable-tests \
                --disable-dependency-tracking CXXFLAGS="${flags}" >/dev/null
            grep -q '^#define HAVE_RESIDFP 1' src/config.h || { echo "configure did not find libresidfp" >&2; exit 1; }
            make -j"${JOBS}" >/dev/null
            make install >/dev/null
        )
    fi
    local opt
    opt=$(grep -o -- '-O[0-9s]' <<<"${flags}" | head -1)
    "${cxx}" -std=c++20 "${opt:--O2}" -o "${WORK}/bin/bench-up-${name}" "${HERE}/bench.cpp" \
        -I"${P}/include" "${P}/lib/libsidplayfp.a" "${P}/lib/libresidfp.a" -lpthread
}

# build_ez <name> <optimisation flags>
build_ez() {
    local name=$1 flags=$2
    local O="${WORK}/build/ez-${name}"
    mkdir -p "${O}"
    echo "libSidplayEZ ${name}: ${EZ_CXX} ${flags}"
    local cxxflags=(-std=c++23 -w ${flags} -DNDEBUG -I"${REPO}/src")
    (
        cd "${REPO}/src"
        find . -name '*.cpp' | sort | while read -r f; do
            o="${O}/$(sed 's#^\./##; s#/#_#g; s#\.cpp$#.o#' <<<"${f}")"
            if [[ ! -f "${o}" || "${f}" -nt "${o}" ]]; then
                echo "${EZ_CXX} ${cxxflags[*]} -c ${REPO}/src/${f#./} -o ${o}"
            fi
        done
    ) | xargs -P"${JOBS}" -I{} sh -c '{}'
    "${EZ_CXX}" "${cxxflags[@]}" -DBENCH_EZ -c "${HERE}/bench.cpp" -o "${O}/bench.o"
    "${EZ_CXX}" -o "${WORK}/bin/bench-ez-${name}" "${O}"/*.o -lpthread
}

clone libsidplayfp https://github.com/libsidplayfp/libsidplayfp
clone libresidfp https://github.com/libsidplayfp/libresidfp

build_ez O3-clang18 "-O3 -msse4.2"
build_ez O2-clang18 "-O2 -msse4.2"

build_upstream latest-O3-sse42-clang "${LIBSIDPLAYFP_LATEST}" "${LIBRESIDFP_LATEST}" clang-18 clang++-18 "-O3 -msse4.2"
build_upstream latest-O3-sse42-gcc   "${LIBSIDPLAYFP_LATEST}" "${LIBRESIDFP_LATEST}" gcc g++ "-O3 -msse4.2"
build_upstream latest-O2             "${LIBSIDPLAYFP_LATEST}" "${LIBRESIDFP_LATEST}" gcc g++ "-O2"
build_upstream v302-O3-clang         "${LIBSIDPLAYFP_WASM}" "${LIBRESIDFP_WASM}" clang-18 clang++-18 "-O3"

ls -1 "${WORK}/bin"
