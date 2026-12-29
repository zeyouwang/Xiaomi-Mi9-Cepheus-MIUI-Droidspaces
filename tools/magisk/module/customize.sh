#!/system/bin/sh
# Sourced by the Magisk app. No partition write in this phase.
[ "$BOOTMODE" = true ] || abort "仅支持从 Magisk 应用本地安装，请勿在 Recovery 中刷此包。"
[ "$API" = 30 ] && [ "$ARCH" = arm64 ] || abort "需要 Android 11 ARM64。"
[ "$MODPATH" = /data/adb/modules_update/mi9_cepheus_rc1 ] || abort "模块路径异常。"
ui_print "小米 9 · RC1 预检和备份。本步骤不会写入 boot。"
set_perm "$MODPATH/runner" 0 0 0700 || abort "无法设置工具权限。"
set_perm "$MODPATH/action.sh" 0 0 0700 || abort "无法设置操作入口权限。"
set_perm "$MODPATH/guard.sh" 0 0 0600 || abort "无法设置校验文件权限。"
set_perm "$MODPATH/Image-dtb" 0 0 0600 || abort "无法设置载荷权限。"
(
    cd "$MODPATH" || exit 1
    . ./guard.sh || exit 1
    mi9_guard || exit 1
    ./runner prepare
) || abort "预检或备份失败。未执行 boot 写入，请核对目标版本并查看上方错误。"
ui_print "预检通过，原 boot 已读回核对。尚未刷入。"
ui_print "把 /data/adb/mi9-cepheus-rc1/boot-before.img 复制到电脑并核对。"
ui_print "正常重启以启用本模块。只有两次主动点「操作」才会写入。"
ui_print "不要在没有外部备份和 USB 恢复能力时继续。"
