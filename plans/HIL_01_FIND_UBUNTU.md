# HIL 1: Get back into your Ubuntu partition

Max 30 words per topic, plus commands. Goal: boot Ubuntu again, or reinstall it into the reserved space, without touching Windows.

## 1. Before anything: BitLocker key
Changing boot settings can trigger BitLocker recovery. In Windows, search "Manage BitLocker". If it's on, save the recovery key to your phone or Microsoft account first.

## 2. Is Ubuntu still installed?
In an **admin Command Prompt**, list the firmware boot entries. If you see an entry named `ubuntu`, it's still installed and only hidden. Skip to topic 4.
```bash
bcdedit /enum firmware
```

## 3. Look at the partitions
Press Win+R and run `diskmgmt.msc`. An Ubuntu partition appears with **no drive letter**, often "Healthy (Primary Partition)", 30+ GB. A black bar marked "Unallocated" means free space.

## 4. One-off boot menu
At power-on, tap the boot-menu key: F12 (Lenovo, Dell), F9 (HP), Esc or F8 (ASUS), F12 (Acer). Choose `ubuntu`. Search "<laptop model> boot menu key" if unsure.

## 5. Or from Windows
Hold **Shift** and click Restart. Then: Troubleshoot → Advanced options → UEFI Firmware Settings. In the BIOS, open the Boot tab and move `ubuntu` above Windows Boot Manager.

## 6. Get the choice menu back
Once in Ubuntu, show the GRUB menu at every boot, then reboot. It should list both Ubuntu and Windows.
```bash
sudo sed -i 's/^GRUB_TIMEOUT_STYLE=.*/GRUB_TIMEOUT_STYLE=menu/; s/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=10/' /etc/default/grub
```
```bash
sudo update-grub
```
No Windows entry? Set `GRUB_DISABLE_OS_PROBER=false` there, rerun `update-grub`.

## 7. Stop Windows interfering
In Windows: Control Panel → Power Options → "Choose what the power buttons do" → untick **Fast startup**. Otherwise Windows keeps its disk locked and the clock drifts.

## 8. Worst case: reinstall Ubuntu
Download Ubuntu 24.04 LTS, flash it to a USB stick with Rufus or balenaEtcher, then boot it using topic 4. Pick "Try Ubuntu" first to check Wi-Fi works.

## 9. Install into the reserved space only
In the installer choose **manual partitioning** ("Something else"). Select only the old Ubuntu partition or the unallocated space, format ext4, mount `/`. Never touch NTFS or the EFI partition's contents.

## 10. Secure Boot
Leave it on. When installing NVIDIA drivers later, Ubuntu asks for a password; after reboot a blue "MOK" screen appears: choose Enroll MOK and type that password.
