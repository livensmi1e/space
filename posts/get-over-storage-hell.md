---
title: "How I get over storage hell"
date: "2025-01-24"
time: "10:10 AM"
description: "Three months with a nearly full C drive led to a Windows reset and a fresh setup."
tags: ["experience"]
---

## Backup plan

Before the reset, the important **files** went onto a 1 TB hard drive. A checklist covered the **environments** and **applications** to reinstall. It was the first attempt, and I was mostly hoping it would work.

## Reset phase

Figuring out the reset took a while. On this machine, Windows downloaded a fresh image and moved the old installation into `windows.old`. The new image needed up to 5 GB, and the C drive only had 2 GB left. Some nervous app uninstalling freed the other 3 GB and the reset could start.

The reset was slow, but seeing the Windows setup screen was exciting. Soon enough, the new desktop was up.

## Recovery phase

Recovery meant getting the data, applications, and development environment back in place.

The original checklist follows.

> Việc cần làm sau khi reset window
>
> - Chuyển Download sang ổ D
> - Tăng font size
> - Tải apps
> - Setup môi trường dev
> - Fix vụ touchpad
> - Login web apps - bookmark bar
> - Thiết kế phương án lưu file
> - Setup vscode
> - Liên kết git và github
> - ssh config

> App
>
> - Docker Deskop
> - Vscode
> - Cisco pt
> - Figma
> - Obsidian
> - Wireguard
> - Zalo

> Environment
>
> - MSSY2
> - Node
> - Go
> - PHP
> - Antlr
> - Java
> - Python
> - Git
> - WSL

Moving 50 GB from D to C meant deleting the adjacent D partition in `Disk Management`, extending C, and creating D again from the remaining space. The result was 147 GB on C and 90 GB on D. Awesome!

Next came the applications. Stack Overflow and the documentation helped confirm which installers could use D. The drive got three folders.

- dev: as it name
- env: storing the binary execution files.
- apps: storing the installation of applications.

These are the installs that put up a fight or taught something new.

## Application

Docker Desktop put up the biggest fight.

### Docker Desktop

WSL 2 and Ubuntu were familiar from before the reset. This was a chance to see a little more of how they fit together.

For Linux containers, the two Docker Desktop backends under consideration were Hyper-V and WSL. WSL was the recommended option for this setup, and it looked like the only one available on this machine.

The `wsl` command was there from the start. A Linux distro still needed downloading. A blog post came to the rescue for this part.

```powershell
Invoke-WebRequest -Uri https://aka.ms/wslubuntu2004 -OutFile Ubuntu.appx -UseBasicParsing
```

The download took ages. The host might have been throttling it, although the cause was unclear.

The command produced a `.appx` package. Renaming it to `.zip` made it possible to unpack it.

```powershell
move .\Ubuntu.appx .\Ubuntu.zip
Expand-Archive .\Ubuntu.zip
```

Then if we run `Ubuntu2004.exe`, it will does the installation right the its locaion, creating the `ext4`. This will automatically inform wsl, so no need to register the distro.

Doing some more fancy commands to ensure:

```powershell
wsl -l -all
wsl -s Ubuntu
```

With Ubuntu available through `wsl`, Docker Desktop was next. Double-clicking the installer gave no choice of folder, so the documented command-line installation came in handy.

```cmd
start /w "" "Docker Desktop Installer.exe" install --wsl-default-data-root=<path> --installation-dir=<path>
```

The `wsl-default-data-root` setting was part of choosing where the Docker WSL data would live. One question remained. What are the different roles of `docker-desktop`, `docker-desktop-data`, and `ubuntu`?

### Zalo

Zalo gave no choice of install folder. The workaround was to move ZaloPC from `%USERPROFILE%/AppData/Local` to D and create a symlink from the original location in cmd.

```bash
mklink /j %USERPROFILE%\AppData\Local\ZaloPC D:\apps\zalo\Zalo
```

Doing so let the apps still access the origin folder but the actual data is stored on new location. Nice to learn this trick.

### VSCode

VS Code let the application go on D, but its extensions still went to `%USERPROFILE%\.vscode` on C. The same symlink trick came in handy.

The VS Code docs also showed a command for choosing the extensions folder.

```bash
code.exe --extensions-dir "D:\apps\vscode\extensions"
```

Nothing changed on this setup. That one is still a mystery.

## Environment

### MSYS2

MSYS2 provided gcc, g++, and other useful commands. The installation docs cover the setup clearly. The original plan was to use it for Python and pip too, but pip wouldn't run and `usr/bin` had no `pip.exe`. The reason is still unclear.

And it seems that gcc can compile cpp file.

### Python

The graphical installer made it possible to choose where Python went. The path entries were `python/3.12.8` for Python and `python/3.12.8/Scripts` for pip.

### Go

The Go installer offered a choice of folders. `GOPATH` was a separate setting. It defaulted to `%USERPROFILE/go` and got moved off C. What Go uses it for was still an open question.

### PHP

The first PHP install failed with a runtime error. Trying another PHP version didn't help. Installing the C++ Runtime Distributable 2015–2022 got it working, though the dependency was still a mystery at the time.

### NodeJs

Hmm, on thing to note is running `npm` is now allow. Why? Because the ExecutionPolicy on Powershell is strict and it does not allow exec any supicous script. So after reading the docs and ask ChatGPT, the safe option is to switch to RemoteSigned.

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned
```

### Git

Git was easy to install. Connecting it to GitHub was the part that had always felt like a black box. These were the options in the notes.

- Password based (Stopped since 2021)
- SSH
- Access token

SSH made sense because the backup of `.ssh` still held the key pair. Restoring it under `%USERPROFILE%` and adding the public key to GitHub got the connection working. From then on, private repos were cloned over SSH.

Fancy command to test auth status:

```bash
ssh -T git@github.com
```

## Result

![Result of setup environment](../../assets/images/writings/result.png)

The reset left plenty of questions and one unexpected win. The touchpad worked again. The problem had been the I2C HID driver.
