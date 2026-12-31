# 快速开始：磊科 N30 Pro 刷入与基础使用

> 适用零售版 Netcore N30 Pro（MT7981B、512 MiB 内存、128 MiB SPI-NAND）。这是基于尚未合并的 [OpenWrt PR #24316](https://github.com/openwrt/openwrt/pull/24316) 的社区构建，已在一台对应硬件上成功从 NAND 启动。不同硬件版本、其他型号或已有不同分区/引导程序的设备不能照搬。

## 1. 下载哪几个文件？
前往 [Release](https://github.com/clre-lab/n30-pro-openwrt/releases/tag/v2027.01.01-n30pro)，普通刷机只需要以下四个文件：

| 文件后缀 | 用途 |
| --- | --- |
| -spim-nand-preloader.bin | SPI-NAND BL2 / 早期引导程序 |
| -spim-nand-bl31-uboot.fip | BL31 与 U-Boot 启动包 |
| -initramfs.itb | 通过 TFTP 在 RAM 中启动系统 |
| -squashfs-sysupgrade.itb | 最终写入 NAND 的系统升级镜像 |

逐个比对 [SHA-256](../checksums/firmware.sha256)。另外三个 .pack 及 sources.tar 是用于复现构建的源码资源，不需要刷入路由器。源码构建请看 [BUILD](BUILD.md)。

## 2. 从原厂固件迁移
此方案涉及修改引导程序和旧系统分区，不是原厂网页直接上传的 factory.bin。请先阅读并遵循 [上游 PR 的安装、回退步骤](https://github.com/openwrt/openwrt/pull/24316)。

1. 核对型号、SoC、内存、闪存及原厂分区布局。备份 BL2、FIP、Factory、当前原厂固件启动槽和存在的 customer 分区，独立校验备份并保存在电脑。不要上传设备专属备份。确保能按上游说明恢复，电源稳定。
2. 电脑网线接 LAN，保持与家庭主网隔离。将网线网卡设为 192.168.0.254/24，启动只读 TFTP 服务，确认原厂管理地址（通常 192.168.0.1）可达。
3. 通过原厂授权的 SSH 登录。把匹配的 preloader 和 FIP 下载到路由器 RAM，逐件核验 SHA-256。按照上游的这款硬件专用迁移步骤写入 BL2、FIP，并分别回读镜像长度校验；任何失败立即停止，不要继续擦除旧系统。确认 Factory 校准分区未被改变。
4. 引导程序确认成功后，按上游说明清空旧 UBI，电脑配置 192.168.1.254/24 的 TFTP，重启路由器。Internet、WPS、Wi-Fi 灯交替闪烁时，短按凹孔 Reset 约 1 秒再松开（不是 WPS，不要长按）。TFTP 应请求 initramfs.itb。完整传输后等待 192.168.1.1 可达。
5. 在临时 OpenWrt 中验证型号、内存、分区、校准分区和 UBI 状态。传入 sysupgrade.itb 到 RAM，再验 SHA-256，执行 sysupgrade -T 做兼容性检测；不使用 -F 绕过失败检查。检测通过后，不保留旧配置地升级。等待自动重启，不要断电。
6. 登录正式 OpenWrt，确认 rootfs_type 为 squashfs、Overlay 可写，并核对 Factory 和 UBI。可用 LuCI 管理页及 SSH 检查。若无法启动，按上游恢复流程使用自己验证过的备份，不要使用他人 Factory 分区。

## 3. 刷完之后怎么用
- 管理页面通常为 http://192.168.1.1。先在隔离 LAN 内为 root 设置强密码，再连接上游网络。
- LuCI 的网络 → 无线：自行设置国家/地区、SSID、强密码；所需无线频段自行启用。不要开放无密码 Wi-Fi。
- 家中主路由 LAN 接入 N30 Pro 的 WAN，确认 WAN 获得上游地址，普通客户端连接 N30 的 Wi-Fi 或 LAN。
- 本固件包含 LuCI、WireGuard、TUN 和无线驱动，不包含共享节点、预设私人密码或个人分流规则。私人服务需要自行配置。
- 可用 [VERIFY](VERIFY.md) 检查版本、镜像和已验证范围。

## 4. 已验证范围
2027-01-01 北京时间：一台匹配的 N30 Pro 完成 RAM 引导、正式 NAND 启动、可写 Overlay、Factory 校准保持、UBI 无坏块、LuCI 响应、5GHz AP 正常启用。未将其他硬件变体、WAN/吞吐长期稳定性或断电恢复视为已全面验证。