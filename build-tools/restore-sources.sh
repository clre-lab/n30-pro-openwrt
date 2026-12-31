#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
die(){ echo "$*" >&2; exit 1; }
[ "$#" -eq 2 ] || die 'Usage: bash build-tools/restore-sources.sh /path/to/release-assets /path/to/new-or-empty-workdir'
[ "$(id -u)" -ne 0 ] || die 'Use a non-root Linux build user.'
here=$(cd "$(dirname "$0")/.." && pwd -P);assets=$(realpath -e "$1");mkdir -p -- "$2";workspace=$(cd "$2" && pwd -P)
[[ ! "$workspace" =~ [[:space:]] ]] || die 'Select a Linux workspace path without spaces.'
[[ -z "$(find "$workspace" -mindepth 1 -maxdepth 1 -print -quit)" ]] || die "Work directory must be empty; nothing has been removed."
(cd "$assets" && sha256sum -c "$here/checksums/source-assets.sha256")
while IFS=$'\t' read -r component revision upstream; do
 [[ "$component" != component ]] || continue
 case "$component" in openwrt) path="$workspace/openwrt";; packages|luci) path="$workspace/openwrt/feeds/$component";; *) die 'Unknown source component';; esac
 [[ "$revision" =~ ^[0-9a-f]{40}$ ]] || die 'Bad commit'
 git -c init.defaultBranch=release-source init -q "$path"
 printf '%s\n' "$revision" > "$path/.git/shallow"
 git -C "$path" index-pack --stdin < "$assets/$component-${revision:0:12}.pack" >/dev/null
 git -C "$path" update-ref refs/heads/release-source "$revision"
 git -C "$path" checkout -q --detach "$revision"
 git -C "$path" fsck --no-reflogs --no-dangling
 git -C "$path" remote add origin "$upstream"
 [[ "$(git -C "$path" rev-parse HEAD)" = "$revision" ]]
done < "$here/configs/source-revisions.tsv"
cd "$workspace/openwrt"
cp "$here/configs/feeds.conf" feeds.conf
git apply --check "$here/patches/0001-optional-host-portability.patch"
git apply "$here/patches/0001-optional-host-portability.patch"
mkdir -p dl
# The checksum-verified release tar contains only flat, regular dl/<upstream-filename> entries.
tar --no-same-owner --no-same-permissions -xf "$assets/n30pro-corresponding-package-sources.tar"
(cd dl && sha256sum --quiet -c "$here/checksums/bundled-package-sources.sha256")
printf 'Exact Git trees and 131 original source archives restored under %s\n' "$PWD"
