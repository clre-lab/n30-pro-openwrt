# 磊科 Netcore N30 Pro：OpenWrt 社区构建

> **新手入口：[快速开始、刷机与基础使用](docs/QUICKSTART.md)** · [下载正式发布包](https://github.com/clre-lab/n30-pro-openwrt/releases/tag/v2027.01.01-n30pro)

针对 **N30 Pro，MT7981B / 512 MiB RAM / 128 MiB SPI-NAND**。这不是磊科官方固件，也不是 OpenWrt 项目发布的正式二进制。设备适配来自 [bfdeh 的固定提交](https://github.com/bfdeh/openwrt/commit/95927965173df3c4ba90232a2e450843d0465e92)（[对应 OpenWrt PR #24316](https://github.com/openwrt/openwrt/pull/24316)）；这里提供通用构建结果、可恢复的精确源码、配置和验收记录。

**先核对机器，不要只看外壳上的「AX3000」。** 本构建的兼容标识是 `netcore,n30-pro`，配置是 `mediatek/filogic → netcore_n30-pro`。不适用于 NX30V2、普通 N30 或 N60。上游还列了 NX35U 别名，此处未验证其硬件版本。已知的一台原机使用原厂版本 `2.0.251231.160302`；这不是对所有同名批次或原厂版本的刷机保证。

## 四个文件分别是什么

| 文件结尾 | 用途 | 不能拿它做什么 |
|---|---|---|
| `-initramfs.itb` | 临时加载到 RAM 的恢复/验证系统 | 不是从原厂网页直接刷入的整盘映像 |
| `-squashfs-sysupgrade.itb` | 已匹配启动链和 raw-UBI 布局的 OpenWrt 系统升级映像 | 不是原厂 `factory.bin`，也不包含工厂校准分区 |
| `-spim-nand-preloader.bin` | 对应 SPI-NAND、DDR3-1866 的 BL2 前导镜像 | 不是内核，不能作为日常升级包使用 |
| `-spim-nand-bl31-uboot.fip` | 含 BL31 与该板专用 U-Boot 的 FIP 镜像 | 不能与其他板型/坏块布局混搭 |

[四文件校验值](checksums/firmware.sha256) · [验收证据](docs/VERIFY.md) · [如何从源码复建](docs/BUILD.md) · [版权和供应商固件](NOTICE.md)

## 从原厂迁移：先确认有退路

这是 **更换启动链并转换 NAND 的 UBI 布局**，不是把 sysupgrade.itb 上传到磊科网页。先通读 [原作者的逐步安装与恢复说明（OpenWrt PR #24316）](https://github.com/openwrt/openwrt/pull/24316)，核对板型、内存、闪存和自己的原厂版本。操作期间用有线 LAN 和稳定电源；先让本机的 TFTP、备份和恢复条件全部就绪，再改变设备。

1. **先备份，后写入。** 按分区名称而非假定的 MTD 编号，保存本机原厂 BL2、FIP、Factory；按上游说明保存当前启动槽的原厂系统，以及存在时的 customer 卷。把备份放到另外一台电脑；核对每份的字节数和 SHA-256 与设备端一致。Factory 含有本机校准和身份信息，私下保存，不能下载别人的替代，也不要上传到公开 issue。
2. **每步写前、写后都校验。** 在电脑对四份 Release 镜像检查[公开 SHA-256](checksums/firmware.sha256)；文件经有线 TFTP 到设备后再次核对。仅按上游指明的分区与顺序操作；BL2 和 FIP 每写一件，就按该文件的精确长度回读比较，再进入下一步。任何回读不符、分区布局不符、无法备份或供电不稳定，停止，不要尝试强制升级。
3. **分清原厂与新引导器两个阶段。** 更换启动链后，TFTP 地址与原厂阶段不同，应使用上游列出的新地址与确切 initramfs 文件名。在交替闪灯的等待窗口按 Reset 选择 TFTP，不要把开机时长按复位当作相同步骤。先在 RAM 系统确认是本板，并用 OpenWrt 自带的镜像检查；再按上游步骤写入本板的 sysupgrade。不要跳过兼容性检测，不要写 Factory。
4. **验收而非只看指示灯。** 冷启动或正常重启后确认实际从 NAND 的 SquashFS 启动、UBI 卷正常、overlay 可写；本机 Factory 摘要仍与私下备份一致。先在隔离有线 LAN 设置管理密码，再接入上级网络。

## 包含什么

Linux 6.18.71、LuCI 管理界面、`wpad-basic-mbedtls`、MT7915/MT7981 无线驱动与固件、`dnsmasq-full`、WireGuard 工具/内核模块及 LuCI 协议页、TUN。见 [实际系统的 176 个运行包](configs/runtime-packages.manifest)。不内置任何 VPN/订阅节点、密钥、个人分流或预设的 Wi‑Fi 名称。首次从**隔离的有线 LAN** 进入后先设管理员密码，再配置 Wi‑Fi 和上联。

本次从 **2026-12-31** 开始编译，四镜像于 **2027-01-01 00:38:40（北京时间）** 验收完成。OpenWrt 版本为 `r0-9592796`。同一台 N30 Pro 于 **2027-01-01 00:49** 从 NAND 启动；此后现场确认 **5 GHz AP 已启用（5180 MHz / 80 MHz，WPA2/WPA3 混合），2.4 GHz 无线电已禁用**。当时未验证客户端关联、无线吞吐或宽带出口；单机、单批次结果不等于所有版本保证。详见[验收记录](docs/VERIFY.md)。
