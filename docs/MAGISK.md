# 小米 9 · Magisk 直装内核 RC1

[回到首页](../README.md) · [中文文档目录](i18n/zh/INDEX.md) · [公开前复核](RELEASE-REVIEW.md) · [English installation and recovery guide](i18n/en/MAGISK.md)

**[下载唯一需要在手机里选择的 ZIP](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip)**　[校验清单](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS)　[安装器源码](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip)　[完整内核源码](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip)

**维护者已在国行小米 9 上实测 RC1 内核，MIUI 启动和日常使用正常。** Magisk 直装包仍为实验版。写入和故障回滚仅在模拟器中验证，尚未在真机上演练从外部备份恢复。只有具备 USB Fastboot 恢复条件的用户才适合试用。**已经运行定制内核的手机请停在这里。** 如果只想使用 Linux，请先确认现有内核是否已经满足 Droidspaces 的要求。

安装器从本机读取当前 boot，保留本机的 Magisk ramdisk，换入 `4.14.190-perf-mi9ds` 内核并更新镜像头和校验信息。无需自己提取、修补或上传 boot。它只负责装内核，Droidspaces、Debian 与桌面需另行部署。

## 先核对手机

| 项目 | 仅支持 |
| --- | --- |
| 机型 | 小米 9，代号 `cepheus`。小米 9 Pro 5G、9 SE 和其他机型均不适用 |
| 系统 | 国行 MIUI `V12.5.6.0.RFACNXM`，Android 11，ARM64，Bootloader 已解锁 |
| 现在的内核 | 由这版原厂内核 `4.14.180-perf-gb24d113` 经正式版 Magisk 31.1 修补，Magisk 已实际生效 |
| 分区 | 非 A/B，boot 为 128 MiB，分区名称、设备路径和镜像布局均须匹配 |
| 准备 | 充电至 50% 以上，建议数据分区剩余至少 1 GiB，已备份个人资料，电脑可通过 USB 识别该机的 Fastboot |

仅装了面具 App、未取得 root 的手机不满足条件。尚未安装面具时，请先阅读 [Magisk 官方安装指南](https://topjohnwu.github.io/Magisk/install.html)。即便机型相同，官方也明确提醒不要使用别人修补的 boot。不要通过改机型属性、替换校验值、删除状态文件或降低系统安全设置来强行继续。

## 操作分两段

**原厂版本检查**　使用安装器修订 2，模块版本号 `versionCode=2`。版本和摘要请以本页为准。旧版 1 对原厂版本的判断有误，请勿使用。

### 一、选 ZIP，先做备份

1. 从可信来源取得文件。在 Windows 里可用 `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` 核对下方完整值。保留 ZIP 原样，勿解压或二次打包。
2. 进入 **Magisk → 模块 → 从本地安装**，选择 `Mi9-Cepheus-RC1-Magisk.zip`。不要用 MIUI 系统更新、Recovery 或 Magisk 首页的「选择并修补一个文件」。
3. 看到`预检通过`后，先按下节把原 boot 复制到手机以外并核对。此时已在手机上保存模块和备份，**尚未写入 boot**。出现失败时先停下，查看错误。
4. 备份核对通过后，正常重启一次以启用模块。这次仍然使用原内核。如果首次重启异常，不继续执行下一段。

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

**备份时机**　模块短描述中提到重启后外存。请以预检完成时的提示为准，在首次重启前就把备份复制到电脑并核验。不要等到写入后再导出。

### 二、明确确认才写入

1. 系统完全启动后，回到 Magisk 模块页，找到「小米 9 RC1 内核」。第一次点 **操作 / Action** 只做核验，显示 `尚未刷写。再次操作将直接修改 boot 分区` 的警告，并保存本次确认状态。
2. 确认有可用的电脑备份，并能独立恢复后，返回模块页，在警告出现 **3 至 90 秒内** 再点一次 **操作**。第二次核验通过后会直接写入 boot，期间保持供电，不退出、不重启。取消时不再点击，等待超过 90 秒。超时后再次操作会重新显示警告。**以控制台输出为准，不连续反复点击。**
3. 只有看到`boot 写入和读回一致，尚未重启。`且模块执行成功，才手动重启。进入 MIUI 后确认 `uname -r` 显示 `4.14.190-perf-mi9ds`，再检查 Magisk、Wi-Fi、相机、移动数据和容器。进入桌面本身无法证明换核成功。

## 把备份留到电脑

模块将原有的完整 boot 和校验记录存放在 `/data/adb/mi9-cepheus-rc1/`，独立于模块目录。**这是本人安装前已含 Magisk 的 boot。** 它与未修补的原厂镜像不同，请私下保留这两种文件。

- **自行复制**　使用自己信任、已有 root 权限的文件管理器，把 `boot-before.img` 和 `ready.sha256` 安全复制到电脑。前者应为 `134217728` 字节，SHA-256 必须等于后者中 `boot-before.img` 那一行的值。`candidate.img` 仅为预计写入内容的摘要，没有同名文件需要寻找。
- **Windows 可选工具**　使用 [Android 官方 Platform-Tools](https://developer.android.com/tools/releases/platform-tools) 和单独下载的 [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1)。先对照 [RC1 校验清单](../releases/v1.0.0-rc1/SHA256SUMS) 核实脚本的 SHA-256。仅通过 USB 连接这一台手机，允许本次 USB 调试及受信电脑的 shell 申请 root。打开 PowerShell，切换到脚本所在目录，将示例里的两个路径换成本机已有路径。备份目标选本地私有、不同步的目录，留出至少 1.5 GiB。系统不允许运行脚本时使用自行复制方式。

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

脚本仅查看机型、固件并读取上述两个文件。它不直接访问 boot 分区，不刷机。导出成功会新建 `mi9-private-…` 目录，保存 `boot-before.img` 和仅含该文件摘要的 `SHA256SUMS`。脚本未签名。看到 `UNVERIFIED.part` 表示该副本不可用。**无法核实备份就不要执行写入操作。**

## 失败和恢复

| 看到的情况 | 怎么处理 |
| --- | --- |
| 预检失败或第一次操作后不想继续 | 停止点击。确认从未进入写入阶段后，可以在 Magisk 移除模块。原有备份保留 |
| `写入失败。已恢复原 boot 并读回确认。` | 停止重试，保存控制台信息。先确认备份和恢复条件 |
| `危险：恢复未验证。`、`读回一致但关闭异常。`、异常中断或没有成功结果 | **不要普通重启或反复尝试。** 保持供电，保留外部备份并准备 USB Fastboot 恢复 |
| 换核后不能开机，或想退回原内核 | 使用已验证的本机 `boot-before.img`。进入 Bootloader Fastboot，在电脑上核实产品代号为 `cepheus`，核对备份 SHA-256 后，仅将这份完整备份恢复到本机的 `boot` 分区。无法确认机型、备份或设备状态时停止操作 |

**卸载模块不会还原内核。** 写入后安装器会阻止重复执行。不要自行清除事务记录，勿把 ZIP 或 `Image-dtb` 当作分区镜像。不要为此擦除数据、写入其他分区或重新锁定 Bootloader。

## 验证范围

- 本包与 [Windows 预编译版](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) 使用相同的公开内核。安装器不带 MIUI 镜像、私人启动文件或 Magisk 本体。安装不会自动重启，不注册开机写入任务。二次确认采用 [Magisk 模块操作入口](https://topjohnwu.github.io/Magisk/guides.html)。
- 在电脑上用 ARM64 QEMU、模拟系统属性、虚拟 GPT 分区和合成 ramdisk 测试。正常写入后完整读回，AOSP 工具校验 boot 本地未签名描述符与摘要、内核和 ramdisk。虚拟分区两侧数据保持不变。校验通过不代表获得厂商签名。
- 单次中途写入错误测试中，进程恢复了原来的 128 MiB，逐字节比对通过。持续注入写入错误时，安装器报告恢复未验证，阻止再次写入。断电、进程终止或硬件故障仍可能导致无法开机。Windows 导出测试使用离线模拟传输。
- 以上模拟测试未覆盖真机 Magisk 界面与权限、UFS 写入、故障回滚或从外部备份恢复。内核实测结果见[验证记录](STATUS.md)，另备有[电脑端工具和源码包](../README.md)。
