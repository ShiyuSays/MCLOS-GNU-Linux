# MCLOS

面向全志 H5（Quark-N）与 240×135 ST7789 Atom 小屏的 ARM64 GNU/Linux 发行版。项目使用自组装的根文件系统、中文启动器、下载器与 Minecraft Java 版游戏会话，复用 Debian 13 的预编译内核和用户态组件。

> 当前仓库包含源码、构建脚本和验证记录，不包含 2 GiB 的预构建镜像 `MCLOS-H5-Atom.img`。镜像校验值见 [`MCLOS-H5-Atom.img.sha256`](MCLOS-H5-Atom.img.sha256)。发布前请先阅读验证范围与已知限制。

## 文档

- [使用说明](使用说明.md)：启动、网络、游戏版本和按键操作。
- [构建说明](构建说明.md)：构建依赖、制镜脚本和验证入口。
- [验证记录](验证记录.md)：QEMU 与虚拟卡测试结果，以及仍需真机确认的项目。

## 仓库内容

| 路径 | 用途 |
| --- | --- |
| `launcher.py`、`download.py`、`game.py`、`hud.py`、`zone.py` | 启动器、下载器、游戏会话和 HUD |
| `Panel.java`、`panel.c`、`mirror.c`、`atom-panel.h` | 板载显示相关程序 |
| `assemble.py`、`setup.sh`、`image.sh`、`export.sh`、`build.ps1` | 运行目录组装与镜像构建 |
| `checks.py`、`verify.py`、`test*.py`、`test-*.sh`、`cached-test.sh` | 检查与测试脚本 |
| `components.txt`、`manifest.json`、`u-boot-sunxi-with-spl.bin` | 构建组件清单和板级材料 |
| `*.log`、`*.png`、`verify.txt`、`调试记录/` | 验证证据与调试记录 |

## 许可

仓库中的 [LICENSE](LICENSE) 为 GNU General Public License v3.0。镜像内复用的第三方组件适用各自的许可。
