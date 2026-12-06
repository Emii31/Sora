#!/usr/bin/env bash
# Use the existing pinned Whisper 1.8.5 static build. No downloads or installation.
set -euo pipefail
if [[ $# -lt 4 || $# -gt 5 ]]; then
    echo 'Usage: build_asr_worker.sh WHISPER_SOURCE WHISPER_BUILD NDK_ROOT OUTPUT [512|256]' >&2
    exit 2
fi
whisper_source=$1
whisper_build=$2
ndk_root=$3
worker_output=$4
context_floor=${5:-512}
case "$context_floor" in 512|256) ;; *) echo 'Unqualified context floor' >&2; exit 2;; esac
source_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cxx="$ndk_root/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android28-clang++"
test -x "$cxx"
test -f "$whisper_source/include/whisper.h"
test -f "$whisper_source/examples/json.hpp"
mkdir -p -- "$(dirname -- "$worker_output")"
"$cxx" -std=c++17 -O2 -static-libstdc++ -pthread "-DSORA_ASR_CONTEXT_FLOOR=$context_floor" \
    -I "$whisper_source/include" -I "$whisper_source/ggml/include" -I "$whisper_source/examples" \
    "$source_dir/asr_worker.cpp" -Wl,--start-group "$whisper_build/src/libwhisper.a" \
    "$whisper_build/ggml/src/libggml.a" "$whisper_build/ggml/src/libggml-cpu.a" \
    "$whisper_build/ggml/src/libggml-base.a" -Wl,--end-group -ldl -llog -o "$worker_output"
"$ndk_root/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip" --strip-unneeded "$worker_output"
