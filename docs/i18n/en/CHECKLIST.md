# Staged acceptance and troubleshooting

[English home](../README.en.md) · [Documentation](INDEX.md)

Copy the stages you need into your own lab notes. Record how you recognized success and which conditions remain untested. Change one group of variables at a time and keep the last working combination.

## Before starting

- [ ] Record hardware codename, region, full ROM version, Android version and running kernel. Keep `cepheus` and `crux` separate.
- [ ] Confirm permission to work on the device. Back up important data and keep your own recovery materials. Label the same-version stock boot and currently working copy by purpose.
- [ ] Verify storage layout, boot header and recovery route. Wireless ADB may disappear if Android cannot start. Stop at host experiments if you have no working recovery path for this phone.
- [ ] Record baseline Wi-Fi, audio, display, fingerprint, storage, SIM and standby behavior. Leave untested features unclassified in later regression results.
- [ ] Record signature, verification-chain and runtime protection differences. Read the [AOSP verified boot flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow). Do not assume a custom image will boot with a locked bootloader.

## Start at the failing stage

| Stage | Successful result | First checks if it fails |
| --- | --- | --- |
| A Kernel | Running configuration matches actual namespaces, cgroups and filesystems | Read permissions, embedded config source, architecture, Kconfig dependencies and whether stock is sufficient |
| B Board | Correct overlay and merged reservations, storage and critical nodes | Board IDs and original layout as well as merge exit status |
| C Modules | Rebuilt import versions, indexes, permissions and timing all match | Interface versions, file labels and first request time separately |
| D Trial boot | Multiple identity checks agree, Android reaches the launcher and user data unlocks | Kernel name, extracted configuration and build ID to detect an old kernel |
| E MIUI | Compare stock logs and confirm essential hardware services | Device manifest and FCM. Separate load errors, conditional probes and generic warnings. |
| F Container | Debian starts and stops, systemd is PID 1, address and DNS work | cgroup version, when environment takes effect, image capacity and lease |
| G Workload | SSH, Java, volume I/O and bridge requests work | Account identity, downloads, daemon and internal network separately |
| H Desktop | Phone and computer reach the expected session with readable Chinese titles and working input | VNC listener, then tunnel, desktop processes and fonts |
| I GPU | Renderer, GPU access and changing window pixels agree | Inherited environment and software fallback control |
| J Restart | Stop the container and reboot normally. Services recover without manual launch. | Boot IDs, first unlock, Wi-Fi reconnection and app background limits |

## Symptoms

### Android and drivers

| Symptom | Next diagnostic |
| --- | --- |
| Magisk has permission but the container still lacks features | Inspect `/proc/1/ns` and the active configuration. Separate missing build options from access errors. |
| `disagrees about version of symbol module_layout` | Compare `Module.symvers` with old module versions and look for mixed builds. |
| Module exists but is missing at boot | Check the actual mount view, dependencies, internal names and SELinux logs before the first request. |
| Android starts but reports an internal problem | Look for `Vendor interface is incompatible`. Compare framework and vendor/ODM manifests from the same firmware before attributing a cause. |
| One RMNET lookup fails while another works | Check the running version, actual path and final active modules. Our extra `5.4-gki` lookup failed while the usual path worked. Verify cellular service with a SIM. |
| Emulator stops at Keymaster | Compare with unmodified matching firmware. If both stop there, record the simulation boundary and leave secure hardware questions for a phone. |

### Debian and desktop

| Symptom | Next diagnostic |
| --- | --- |
| `systemd` will not stabilize | Compare `systemd --version`, `findmnt -t cgroup,cgroup2` and `/proc/1/cgroup`. This legacy setup cannot be carried straight over to systemd 258. |
| `docker info` works but tasks fail | Start with a local ARM64 image to separate downloads from execution, then test tasks, volumes, bridges and ports. |
| First SSH attempt times out after boot | Wait for Wi-Fi and a container address. Check the phone’s LAN address, permitted sources and forwarding before retrying. |
| AVNC works but computer VNC fails | Verify SSH from the computer, then the local port, allowed server-side tunnel target and actual VNC bind address. |
| Body text works but titles show boxes | Check the title font and start time of `xfwm4`. Save work and reopen the full graphical session. |
| Enabling GPU access loses the desktop | Restore the Xvnc listener, then pass GPU settings only to applications. Check X authority, groups, ICD files and renderer. |
| `hardinfo` installed but command missing | Debian 13 [hardinfo](https://packages.debian.org/trixie/hardinfo) is a transitional package. Try `hardinfo2` or `硬件信息` (“Hardware Information”). One report without benchmarks took about 40 seconds. |

## Feedback template

Submit enough to identify the problem with only the relevant log lines. Remove usernames, LAN addresses, serial numbers, MAC, IMEI, network names, keys and tokens. Include only relevant configuration changes and avoid full diagnostic bundles.

```md
### Environment
- Device codename / SoC / RAM
- ROM region and version / Android version / target FCM
- Kernel version, source commit and change summary
- Root method / SELinux state
- Droidspaces version / rootfs architecture and release / systemd version
- Graphics driver and VNC versions / network mode

### Minimal reproduction
1. Last successful check
2. The one change made this time
3. First failing stage and reproduction count

### Evidence
- Expected and observed behavior
- Relevant configuration and redacted log excerpt
- Physical device, emulator or static host check
- Retest with the original configuration
- What remains untested
```

## Useful additional experiments

Record the model, software version, conditions, repetitions and measurements. Evidence for these items is still limited.

- Test service availability before and after first unlock. Measure reboot-to-login time on the same network.
- Compare power and temperature with the container stopped, services alone and an idle desktop. Match screen, network and charging conditions and record elapsed time.
- Disconnect and restore Wi-Fi. Distinguish address changes, service exits, Android background restrictions and expired tunnels.
- Test SIM calls, SMS, mobile data, earpiece, speaker, microphone and Bluetooth audio separately.
- Check target applications for System V IPC dependencies, especially shared memory and interprocess semaphores.
- Test the recovery procedure on a dedicated phone with an independent recovery route. Repeat separately for different ROMs, kernel upgrades and OTA updates.

---

[English home](../README.en.md) · [Documentation](INDEX.md)
