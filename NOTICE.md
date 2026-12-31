# 版权、来源与固件文件

本仓库的原创重建辅助代码和说明适用根目录 [MIT 许可](LICENSE)。对上游构建文件所作的 [宿主兼容补丁](patches/0001-optional-host-portability.patch) 继续遵守对应上游文件许可证。**不把 OpenWrt、Linux、U-Boot 或供应商固件统一改成 MIT/GPL。** 设备适配工作来自固定的 bfdeh/OpenWrt 上游；clre-lab 只整理本次构建与验收材料。

- **OpenWrt 框架和补丁**：见 [OpenWrt COPYING](licenses/OpenWrt-COPYING.txt) 与 [SPDX 文本](licenses/OpenWrt/)。packages 和 LuCI 的每个软件包遵守各自许可证。三个精确 Git 快照保留上游文件及原版权。
- **Linux 6.18.71 / U-Boot / Trusted Firmware-A**：[Linux COPYING](licenses/Linux-COPYING.txt)、[U-Boot 说明](licenses/U-Boot-README.txt)、[ATF 许可](licenses/Trusted-Firmware-A-license.rst)。本板 U-Boot 使用 2026.07 版本，具体补丁与配置在核心固定树内。MediaTek ATF 归档含供应商提供的预编译 DRAM 初始化库，不能理解为公开了供应商未提供的 DRAM C 源文件。
- **运行包**：[176 项实际包、版本、配方、授权声明](licenses/runtime-package-index.tsv)。少数配方本身未声明包级授权，应查看对应固定源码的文件头和 LICENSE，不能从空字段猜测。包级声明不替代每个源文件/捆绑资源的实际授权。
- **MediaTek 无线微码 `mt7981_rom_patch.bin`、`mt7981_wa.bin`、`mt7981_wm.bin`**：来自固定 mt76/firmware 归档，附[原始二进制再分发条件](licenses/MediaTek-mt76-firmware.txt)。
- **`mediatek/mt7981_wo.bin`**：来自 Linux firmware，附 [LICENCE.mediatek](licenses/linux-firmware-LICENCE.mediatek)。它是供 MediaTek 芯片设备使用的独立未改动固件文件，不因与 Linux 一起分发而转为 GPL。
- **`inside-secure/eip197_minifw/{ifpp,ipue}.bin`**：附 [LICENCE.inside-secure](licenses/linux-firmware-LICENCE.inside-secure)；以上来源的对应条目见 [WHENCE 摘录](licenses/firmware-WHENCE-excerpts.txt)。
- **`regulatory.db`**：见 [wireless-regdb 授权](licenses/wireless-regdb-LICENSE.txt)。
- **源码随二进制提供**：同一发布的三个源快照、131 个原版源码归档、所有 137 项锁定散列、配方树、实际完整配置、构建补丁和脚本用于获取、审查和复建。没有私人签名钥匙、Router Factory 或用户 NAND 备份。六项未重新分发的下载见 [BUILD](docs/BUILD.md)，包括整个多厂商固件集、与此板无关的 Broadcom 归档和四个主机构建工具。
