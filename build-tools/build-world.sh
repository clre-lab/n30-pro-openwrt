#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -Eeuo pipefail
[[ "$#" = 1 && "$(id -u)" != 0 ]] || { echo 'Usage (non-root): bash build-world.sh /path/to/work/openwrt' >&2;exit 2; }
here=$(cd "$(dirname "$0")/.." && pwd -P); cd "$1";s=$(pwd -P)
cmp .config "$here/configs/build.full.config"
(cd dl && sha256sum --quiet -c "$here/checksums/all-137-upstream-inputs.sha256")
for x in help2man python3 git make;do command -v "$x" >/dev/null;done
# fakeroot is built by OpenWrt's pinned host recipe; a separate host fakeroot executable is optional.
if [[ "${N30_VERIFY_ONLY:-0}" = 1 ]];then echo 'PASS: exact effective config and 137 verified archives; no compilation started.';exit 0;fi
unset MAKEFILES; export LC_ALL=C GIT_TERMINAL_PROMPT=0
jobs=${N30_JOBS:-4};[[ "$jobs" =~ ^[1-9][0-9]*$ && "$jobs" -le 64 ]]
args=()
if [[ "${N30_WSL_HOST_WORKAROUNDS:-0}" = 1 ]];then
 # Seed the pinned Ninja before asking Meson to probe the single-argument wrapper in a fresh workspace.
 if [[ ! -x "$s/staging_dir/host/bin/ninja" ]];then make -j1 tools/ninja/compile V=s;fi
 export N30_REAL_NINJA="$s/staging_dir/host/bin/ninja"
 export N30_WSL_ELFUTILS_RECHECK=1 N30_MESON_SETTLE_HELPER="$here/build-tools/meson-real-time.py" N30_AUTOCONF_SETTLE_HELPER="$here/build-tools/autoconf-real-time"
 export CMAKE_BUILD_PARALLEL_LEVEL=1 CTEST_PARALLEL_LEVEL=1 CARGO_BUILD_JOBS=1 NUM_JOBS=1 RAYON_NUM_THREADS=1 GOMAXPROCS=1 OMP_NUM_THREADS=1
 chmod u+x "$here/build-tools/ninja-j1" "$here/build-tools/autoconf-real-time"
 args+=("NINJA=$here/build-tools/ninja-j1")
fi
make -j"$jobs" tools/compile "${args[@]}" V=s
make -j"$jobs" toolchain/compile "${args[@]}" V=s
make -j"$jobs" world "${args[@]}" V=s
printf 'Images produced under %s/bin/targets/mediatek/filogic\n' "$s"
