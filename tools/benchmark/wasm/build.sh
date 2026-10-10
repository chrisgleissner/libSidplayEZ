#!/usr/bin/env bash
#
# Compiles libSidplayEZ to WebAssembly with the same toolchain and flags as the
# libsidplayfp-wasm 1.0.1 release (Emscripten 3.1.74, -O3, -fwasm-exceptions, no
# pthreads), to measure what basing libsidplayfp-wasm on this fork would involve.
# It is a measurement probe, not a supported build.
#
# usage: tools/benchmark/wasm/build.sh [emscripten image]
# Output: tools/benchmark/.work/wasm/out/libsidplayez.{js,wasm}
#
# Patches applied to a copy of src/ (the repository is not modified):
#   Emscripten without pthreads cannot construct std::thread, so the three
#   std::thread uses (player.cpp and both FilterModelConfig*.cpp) are replaced by
#   InlineThread (inline_thread.h), which runs the callable on construction.
# The binding (bindings-ez.cpp) is minimal: load, select song, render float stereo.

set -euo pipefail

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "${HERE}/../../.." && pwd)
WORK=${WORK:-${HERE}/../.work}/wasm
IMAGE=${1:-emscripten/emsdk:3.1.74}

rm -rf "${WORK}"
mkdir -p "${WORK}/out"
cp -r "${REPO}/src" "${WORK}/src"
cp "${HERE}/inline_thread.h" "${WORK}/src/"
cp "${HERE}/bindings-ez.cpp" "${WORK}/"

sed -i 's|#include <thread>|#include <thread>\n#include "inline_thread.h"|; s|std::thread (|InlineThread (|g' "${WORK}/src/player.cpp"
for f in "${WORK}"/src/sidplayfp/residfp/FilterModelConfig{6581,8580}.cpp; do
    sed -i 's|#include <thread>|#include <thread>\n#include "../../inline_thread.h"|; s|std::thread (|InlineThread (|g' "${f}"
done
if grep -rn 'std::thread (' "${WORK}/src" --include='*.cpp' --include='*.h'; then
    echo "unpatched std::thread use left" >&2
    exit 1
fi

cat > "${WORK}/inner.sh" <<'EOF'
set -euo pipefail
cd /w
FLAGS="-std=c++23 -O3 -fwasm-exceptions -DNDEBUG -w -Isrc"
mkdir -p obj
for f in $(cd src && find . -name '*.cpp' | sort | sed 's#^\./#src/#') bindings-ez.cpp; do
    echo "em++ ${FLAGS} -c ${f} -o obj/$(echo "${f}" | tr '/' '_' | sed 's/\.cpp$/.o/')"
done | xargs -P4 -I{} sh -c '{}'
em++ obj/*.o --bind -fwasm-exceptions -O3 -sASSERTIONS=0 -sMODULARIZE=1 -sEXPORT_NAME=createLibsidplayez \
    -sEXPORT_ES6=1 -sALLOW_MEMORY_GROWTH=1 -sFORCE_FILESYSTEM=1 -sENVIRONMENT=web,worker,node \
    -sDEFAULT_LIBRARY_FUNCS_TO_INCLUDE='[$ccall,$cwrap]' -sEXPORTED_RUNTIME_METHODS='[FS,PATH,cwrap,ccall]' \
    -o out/libsidplayez.js
EOF

docker run --rm --entrypoint bash -e EMSDK_QUIET=1 -v "${WORK}:/w" "${IMAGE}" \
    -c 'source /emsdk/emsdk_env.sh >/dev/null 2>&1; bash /w/inner.sh'

ls -l "${WORK}/out"
echo "gzip -9: $(gzip -9 -c "${WORK}/out/libsidplayez.wasm" | wc -c) bytes"
