# rEFInd FastDraw

This project aims to improve the UX of the rEFInd boot manager by implementing a fast drawing mechanism
alongside other general improvements and config suggestions.

## System Specs

| Unit | Value |
|---|---|
| Hardware | Ryzen 7 5800X, NVIDIA GeForce RTX 3080, Monitor LG, 2560x1440, MSI |
| Firmware | American Megatrends 5.17 (MSI Click BIOS 5), EFI 2.70, **GOP only** (no UGA, no CSM)|
| Boot menu | MSI Click BIOS 5, `Boot Mode: UEFI`, `Secure Boot: Enabled`, `Fast Boot: Disabled` |
| OS | Linux Mint 22.3 (Ubuntu 24.04 based) and Windows 11, Dual-Boot |
| Datenträger | Samsung SSD 970 EVO |
| ESP | `/dev/nvme0n1p2`, vfat, mounted at `/boot/efi` (fmask=0077), UUID `5C59-1CAA`, PARTUUID `dd0d922b-5b5f-4f94-a601-d84121a30cb0` |
| rEFInd | 0.13.2, package `refind 0.13.2-1`, per `apt-mark hold` |
| Toolchain | `gnu-efi 3.0.15-1build1`, `build-essential`, `sbsigntool 0.9.4` |
| Theme | [Finn Term](https://github.com/FaeArtz/refind-finn-term) by [FaeArtz](https://github.com/FaeArtz) |

### Boot entry configuration

0000: `Ubuntu` :arrow_right: '`/EFI/ubuntu/shimx64.efi`'<br/>
0001: `Windows Boot Manager` :arrow_right: '`/EFI/Microsoft/Boot/bootmgfw.efi`'<br/>
0002: 'rEFInd Boot Manager' :arrow_right: '`/EFI/refind/refind_x64.efi`'

Boot order: `0002,0000,0001` (per `efibootmgr -v`). Boot current should be `0002`.

## Goals

Using the resource heavy "Finn Term" theme, causes rEFInd to draw the background, simultaneously scan the config for all
the settings and boot entries, to then redraw the full scene again, which causes a noticeable dual weep drawing effect.

This project aims to remove that dual sweep and replace it with an optimized single sweep while ensuring no unwanted
side effects for both Windows and Linux boot. This project also includes benchmark tests for measurement, as well as 
general config suggestions to improve the UX of rEFInd.

## Installation

## Build Instructions

## Disclaimer

This project is provided as-is, without any warranty or guarantee. Use at your own risk. 
It is not tested on other hardware or firmware configurations, and may not work as expected in all environments.

The original software and themes used in this project are the property of their respective authors. 
This project is not affiliated with or endorsed by the original authors.

Therefore, this repository only provides `*.patch` files to be applied to the original rEFInd and theme sources and
configs for you to use. Benchmark tests can be found in `.source/tests/`.