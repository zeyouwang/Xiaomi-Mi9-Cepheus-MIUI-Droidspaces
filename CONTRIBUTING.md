# 参与项目 · Contributing

[项目首页](README.md) · [English overview](docs/i18n/README.en.md) · [范围和许可](LICENSE.md) · [公开前复核](docs/RELEASE-REVIEW.md)

## 报告问题

请先对照[验证记录](docs/STATUS.md)和[核对清单](notes/docs/validation.md)。同一现象可能出现在不同环节，请写清最后一个确认正常的步骤。无需为了提交报告而再次刷机或复现写入失败。

| 信息 | 建议填写 |
| --- | --- |
| 版本 | 设备代号、MIUI 地区与完整版本、Android 版本、当前内核版本 |
| 来源 | 仓库提交或包名、发布标签、安装器修订号、相关软件版本 |
| 阶段 | 检查、编译、备份、首次确认、写入后读回、冷启动、容器或桌面 |
| 现象 | 最小复现步骤、预期结果、实际结果、脱敏后的少量错误行、最后正常状态 |
| 验证范围 | 电脑、模拟器、原型机或该版本真机。未测项请注明 |

**不要提交** boot、ramdisk、分区转储、原始日志、序列号、IMEI、MAC、网络地址、二维码、密码、密钥或带个人路径的截图。对无法判断是否含有敏感内容的文件，只提供文字概述。涉及安全问题时，请勿在公开 Issue 中提交可直接利用的细节或真实数据。

## 代码和文档

1. 说明变更原因和验证方法。引用上游时提供项目、精确提交、修改范围和适用声明。保留现有署名和许可证。内核修改请标明变更及日期。仅提交有权贡献的内容。
2. 检查未跟踪文件和暂存差异。构建输出、原始归档和设备文件放在仓库外。涉及设备写入的改动应提供失败路径和恢复验证记录，电脑模拟与实机结果分列。
3. 修改首页时同步维护简体中文、英语、土耳其语、日语、印尼语、葡萄牙语和法语。命令、型号、校验值、风险及适用范围不能在翻译时改变。详细工程资料以简体中文为主，另有[英文安装与恢复指南](docs/MAGISK.en.md)。
4. 在完整检出目录中执行下方离线检查。它检查本仓库内的文档链接和跨语言关键字段。外部站点可用性需另外复核。

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

未改动的 RC1 源码可在 Linux 上运行 `bash build.sh check`。本地修改过源码后，使用全新目录和 `bash build.sh edited`，另行核查修改内容。不要为了让旧版校验通过而覆盖 RC1 的清单或标签。提交新版本时同时维护源码、补丁、校验记录和测试边界。

## English

When reporting a problem, include the device codename, exact firmware, kernel and tool versions, release or commit, stage, expected result, actual result and the last known good step. Distinguish host checks, simulation, the development phone and a physical test of the exact package. Never repeat a partition write just to file an issue.

Use a small, redacted excerpt. Keep personal images, raw logs, serial numbers, IMEI, network identifiers, credentials and keys out of issues and Git history. Do not disclose sensitive security details publicly.

Explain your changes and tests. Cite the upstream commit and preserve attribution, change notices and applicable terms. Keep all seven overview pages consistent. Run the offline documentation checks above in a complete checkout. Record any untested scenarios. See [license scope](LICENSE.md) and [release review](docs/RELEASE-REVIEW.md) before redistributing artifacts.
