# 已证明的事与尚需上板验证的事

| 项目 | 离线验证结果 |
|---|---|
| 整体构建 | 正常 `make world` 返回 0；固定 3 个 Git 提交、137 个归档 SHA-256 核对；116 个真实 prepare 目标（含 18 个 host 目标）。 |
| 板型 | 两个 ITB 的默认 `config-1` 均引用实际 DTB，读取到 `netcore,n30-pro`；目标带 `ubi` 区域 `0x580000 + 0x7a80000`，为 raw UBI。不是从其他板型猜测布局。 |
| 引导部件 | BL2 与固定的 MT7981 SPI-NAND DDR3-1866 构建件一致；FIP 的 BL31、非安全世界 U-Boot 两部分均可解析。 |
| FIT 内容 | 实际取出并验证内嵌哈希。临时镜像有内核、DTB、initramfs；升级镜像有内核、DTB、真实 SquashFS，升级元数据匹配本设备。四个对外文件在导出后另算 SHA-256。 |
| Wi‑Fi 与管理工具 | 主机要求 45 项通过；AP 和 supplicant 各自的对象及五个候选符号独立验证；实际 ARM64 `wpad` 和两个正确入口位于根文件系统；可见 LuCI、`wg`、`dnsmasq`。这些是产物检查，不是无线吞吐或覆盖实测。 |
| 隐私 | 从两个 ITB 实际读出两份根文件系统：initramfs 963 个常规文件、升级镜像 962 个。没有用户节点、私密 Wi‑Fi、设备校准备份、预设管理员口令、预装 SSH 主机私钥。APK 验证文件是公钥。 |
| 重新准备工程 | 在崭新 Linux 目录，用发布脚本恢复 3 个固定 Git 工作树与 131 个来源归档；运行离线 feeds 索引和 make defconfig 后，完整配置与原构建逐字节一致。没有将这项测试宣传为第二次完整重编或逐字节可复现。 |

机器可读记录：[四件结构与哈希](artifact-validation.json)、[两个根文件系统](rootfs-acceptance.json)、[四件 SHA-256](../checksums/firmware.sha256)。

**真机验收（2027-01-01 00:49，北京时间）：** 已在一台对应的磊科 N30 Pro 上从 **NAND 的 SquashFS 正式系统** 启动，不仅是 RAM 临时引导。见到板型 Netcore N30 Pro、OpenWrt r0-9592796 / Linux 6.18.71。UBI 挂载成功，检测到 `fit`、`rootfs_data`、`ubootenv`、`ubootenv2` 等预期卷，overlay 可写；样机报告 0 坏块（不代表其他设备）。LuCI 的 HTTP 请求返回 200，`wg` 和 `dnsmasq` 位于系统内。对照该机刷前、刷后读取结果，Factory 校准区未变；不公开样机的哈希、MAC、序列号或备份。

**后续无线检查（2027-01-01，北京时间）：** 在同一台设备上，5 GHz 无线电已进入工作状态，AP 工作于 5180 MHz、80 MHz 信道宽度，配置 WPA2/WPA3 混合认证；2.4 GHz 无线电处于禁用状态。这是 AP 侧的状态，不是终端已连接或速率实测。

**尚未验收：** 手机等终端的真实关联与数据传输、无线吞吐/覆盖、WAN 出口、长时稳定性、断电恢复、其他硬件批次及原厂网页直接升级。

**首次接入：** 原厂版本 `2.0.251231.160302` 仅是本次已知设备信息，无公开原厂发布包散列可供比对，不能用某台设备的备份、Factory 或整盘散列代替。所有设备私有备份均不发布。

可在 Linux 主机上独立重跑：将 `fdtget`、`dumpimage`、`unsquashfs` 和 Trusted Firmware-A 的 `fiptool` 放入 `PATH`（`fiptool` 也可用本构建 `staging_dir/host/bin` 内的版本），然后从仓库根目录运行 `python3 build-tools/verify-artifacts.py /path/to/release-assets`。脚本只检查下载物，不访问路由器、不写固件。
