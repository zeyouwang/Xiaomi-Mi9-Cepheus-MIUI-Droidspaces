# Mi 9 Wi-Fi tray for Anland KDE

[简体中文完整安装与排查指南](README.md)

The tray shows nearby networks and lets you connect from the Anland KDE desktop. Android manages the Mi 9 radio and saves profiles. Switching Wi-Fi changes the connection for both MIUI and Debian and can interrupt SSH, VNC and wireless ADB. Switch from the phone itself.

![Wi-Fi list and connection dialog with sample networks](preview.png)

## Setup

1. Use a rooted Xiaomi Mi 9 (`cepheus`) running Android 11 with Magisk, Droidspaces, Debian 13 ARM64 and an already working Anland KDE Wayland session. The prototype was tested on MIUI `V12.5.6.0.RFACNXM`.
2. In this directory on your PC, run `bash build.sh` with JDK 17, Bash, curl and sha256sum available. The script verifies the D8 download and creates `build/wifi.jar`.
3. In the Debian container, copy the tray files into one directory. From Konsole **inside Anland KDE**, run `sudo apt install --no-install-recommends python3-pyqt6`, then `bash install-debian.sh`. Save the runtime directory and UID printed by the installer.
4. With the Mi 9 authorized in ADB, run the following on the PC. Replace the placeholders with your Droidspaces container name and the Debian installer's output. Use `adb -s SERIAL` if more than one device is attached.

~~~sh
adb shell "mkdir -m 700 /data/local/tmp/mi9-wifi-stage"
adb push build/wifi.jar mi9-wifi.sh install-android.sh /data/local/tmp/mi9-wifi-stage/
adb shell "su -c 'sh /data/local/tmp/mi9-wifi-stage/install-android.sh CONTAINER RUNTIME_DIR UID'"
~~~

5. Tap the wireless icon in the Anland KDE tray or search the application menu for **小米 9 Wi-Fi**. Tap **重新扫描** to rescan. Pick a network and confirm with **连接**. Saved personal networks can reuse the MIUI profile. The status bar shows **已连接** when MIUI reports the selected network is connected.

## Troubleshooting and removal

- Keep Wi-Fi enabled in MIUI. If the app is waiting for the Android side, check `adb shell "su -c 'pidof mi9.wifibridge'"` and check the three lines in `/data/adb/mi9-wifi/settings`. The configured runtime directory must match the KDE session and have mode `0700`.
- To disable future starts, create `/data/adb/mi9-wifi/disable` as Android root. In the Android shell, use `pidof mi9.wifibridge` and `ps -A` before terminating the specific bridge PID. The Magisk entry is `/data/adb/service.d/mi9-wifi.sh`. To restore, remove the empty disable file and run the entry as root. Disable the tray separately in KDE Autostart.
- To uninstall, stop the bridge and remove its Magisk entry, files under `/data/adb/mi9-wifi`, and the empty directory. Exit the Debian tray, remove `/opt/mi9-wifi/tray.py` and remove the app-menu and autostart copies of `mi9-wifi.desktop` from the Anland KDE user's directories.
- Supported networks include personal WPA/WPA2, WPA3, WPA2/WPA3 transitional, open and OWE. Use MIUI for hidden SSIDs and enterprise authentication.

The Mi 9 prototype was tested for scanning, current connection state, saved network detection and tray activation. The connection dialogs and timeout handling were tested with fixtures. A real network switch and a cold boot remain unverified. Daily use is local to the phone over a Unix socket. The Android helper runs as root and checks the desktop UID before accepting requests.

Original code uses the [MIT License](../../LICENSES/MIT.txt). Documentation and the preview use [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt), attributed to zeyouwang.
