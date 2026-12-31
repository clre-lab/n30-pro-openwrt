#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
[[ "$#" = 1 && "$(id -u)" != 0 ]] || { echo 'Usage (non-root): bash prepare-config.sh /path/to/work/openwrt' >&2;exit 2; }
here=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$1"; [[ -f include/toplevel.mk && -f feeds.conf && -d feeds/packages/.git && -d feeds/luci/.git ]]
while IFS=$'\t' read -r component revision upstream;do
 [[ "$component" != component ]] || continue
 case "$component" in openwrt) p=.;;packages|luci) p="feeds/$component";;*) exit 2;;esac
 [[ "$(git -C "$p" rev-parse HEAD)" = "$revision" ]]
done < "$here/configs/source-revisions.tsv"
# -i means index existing local feeds; do not refresh to a newer branch head.
./scripts/feeds update -i -a
./scripts/feeds install -a
cp "$here/configs/build.diffconfig" .config
unset MAKEFILES; make defconfig
grep -Fxq 'CONFIG_TARGET_mediatek_filogic_DEVICE_netcore_n30-pro=y' .config
for pkg in wpad-basic-mbedtls kmod-mt7915e kmod-mt7981-firmware mt7981-wo-firmware dnsmasq-full luci luci-proto-wireguard kmod-tun kmod-wireguard wireguard-tools;do
 grep -Fqx "CONFIG_PACKAGE_$pkg=y" .config || { echo "Missing required selected package: $pkg" >&2;exit 1; }
done
# A different configuration is an audit failure, not a reason to force-flash a different binary.
cmp "$here/configs/build.full.config" .config || { echo 'Full effective config changed; review with diff before compiling.' >&2;exit 1; }
