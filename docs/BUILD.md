# 从固定源码复建

## 主机与输入

使用常规 Linux 或 WSL2 的 **ext4** 工作目录，不要在 NTFS 的 `/mnt/c`、`/mnt/d` 上原地编译，不要用 root 编译，路径不要有空格。此构建使用 Ubuntu 24.04、x86-64 GNU/Linux、GCC 15.3.0 / musl 目标工具链。建议预留 35–50 GiB，内存余量不足时降低并发；不要为加速关闭构建检查或改宿主时钟。

安装 [OpenWrt 的正式构建依赖](https://openwrt.org/docs/guide-developer/toolchain/install-buildsystem)。本次 Ubuntu 主机还用到 `help2man`、`libcap-dev`、`zstd`；项目会从已固定源码构建宿主 fakeroot；离线验收使用 `device-tree-compiler`、`u-boot-tools`、`squashfs-tools`。先准备好依赖，再以普通用户操作。

从同一发布下载三个 `.pack`、`n30pro-corresponding-package-sources.tar`，放在同一目录。包里只有三个仓库这些固定提交的 Git 对象（浅边界，不是完整开发历史），以及选定的 131 个原版归档；不会导入他人的本地 Git 设置、密钥或构建缓存。三个上游地址和完整提交见 [source-revisions.tsv](../configs/source-revisions.tsv)，完整下载清单见 [137 个输入的 SHA-256](../checksums/all-137-upstream-inputs.sha256)。

```bash
# 在本发布的小型说明/脚本仓库根目录。目录示例应换成自己的位置。
ASSETS=/absolute/path/to/release-assets
WORK="$HOME/n30-rebuild"
bash build-tools/restore-sources.sh "$ASSETS" "$WORK"
bash build-tools/prepare-config.sh "$WORK/openwrt"
```

恢复脚本会先核验源包 SHA，拒绝覆盖非空工作目录，再离线恢复准确 Git 树、应用[可审计宿主构建补丁](../patches/0001-optional-host-portability.patch)并解开 `dl/`。配置脚本给两个现有 feed 生成本地索引，不拉取最新版本；它从 diffconfig 生成最终配置并逐字节比对原构建完整配置。不要改成不加锁的 `feeds update -a`。

## 六个不随压缩包分发的输入

先把以下**校验一致**的文件放进 `$WORK/openwrt/dl/`。如果已有本地缓存，无需联网。同一文件可从授权镜像获取，以下是对应的原厂或 OpenWrt 固定入口：

- `linux-firmware-20261124.tar.xz`：[kernel.org 原版](https://cdn.kernel.org/pub/linux/kernel/firmware/linux-firmware-20261124.tar.xz)。整个约 649 MiB 的多厂商归档没有被重新打包；实际系统只包含 [NOTICE](../NOTICE.md) 所列目标芯片固件。
- `broadcom-wl-4.150.10.5.tar.bz2`：[OpenWrt 上游缓存](https://sources.openwrt.org/broadcom-wl-4.150.10.5.tar.bz2)。这是完整预下载集合中的额外输入；本机用的是 MediaTek，无 Broadcom 无线固件安装进系统。
- `cargo`、`rustc`、`rust-std`、`llvm-tools` 的 `1.99.1-x86_64-unknown-linux-gnu.tar.xz`：从 [Rust 官方发行目录](https://static.rust-lang.org/dist/) 下载对应完整文件名。这四个是 x86-64 构建主机的预编译工具，不是路由器的 ARM64 程序。精确文件名和哈希在 [origin-only-inputs.sha256](../checksums/origin-only-inputs.sha256)。

```bash
REPO="$PWD"
(cd "$WORK/openwrt/dl" && sha256sum -c "$REPO/checksums/all-137-upstream-inputs.sha256")
N30_JOBS=4 bash build-tools/build-world.sh "$WORK/openwrt"
```

脚本按 `tools/compile → toolchain/compile → world` 执行真实构建，不连接路由器、不写任何闪存。精确源码/配置不保证第三方重编 SHA 与本发布逐字节一致，例如本机生成的 APK 公私钥不同。不要导入他人的包签名私钥。要核对下载的本次发布物，用 [firmware.sha256](../checksums/firmware.sha256)，不要把重建输出当作官方签名。

## 本次 WSL 的宿主修正

本次实际编译使用 6 个顶层任务，嵌套 Ninja 和部分语言工具限单任务，离线网络命名空间中只有 loopback 供 fakeroot 本机通信。若墙钟存在偶发的约 12 秒向后跳变，可设置 `N30_WSL_HOST_WORKAROUNDS=1` 再用同一入口；这只让特定宿主生成步骤等待真实时间赶上已有输入，并保留原版 Meson/Autoconf 的校验。所有源码仍锁 SHA。不要设置全局 `MAKEFILES`，它会影响 hostapd/WPA supplicant 两种构建对象的路径。补丁仅修改三个宿主构建配方，不删任何认证功能、不开后门。

第三方软件的许可证、源包和配方对照见 [运行包索引](../licenses/runtime-package-index.tsv)。Linux、U-Boot、其他 copyleft 组件的对应源码在本发布源资产、固定树和补丁内；供应商固件为单独授权，不承诺提供其未公开的芯片微码源代码。
