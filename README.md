# Vial+

Vial+ is a fork of the Vial desktop app with a navy and teal theme and Bluetooth configuration for supported ZMK keyboards. It runs on Windows, Linux, and macOS.

![Vial+ desktop keymap editor in the navy and teal theme](docs/vial-plus-desktop.png)

*Vial+ running offscreen with a simulated Sofle Choc Wireless device.*

## Downloads

Download the GitHub Actions builds from [Vial+ Releases](https://github.com/tangbonze/vial-gui/releases/latest).

| Platform | Architecture | Package |
| --- | --- | --- |
| Windows | x64 | ZIP |
| Linux | x64 | TAR.GZ |
| macOS | Apple Silicon | DMG |

## Connect a keyboard

- **USB** — Plug in a Vial-compatible keyboard with a USB data cable and select it in Vial+.
- **Bluetooth** — Use [zmk-vial](https://github.com/tangbonze/zmk-vial) firmware with `CONFIG_FT_VIAL_BLE=y`. Pair the keyboard in your operating system, then open Vial+ and choose **Connect Bluetooth**. Enable Bluetooth access when macOS prompts for it. Linux requires a running BlueZ service.
- **Browser** — [Vial+ Web](https://tangbonze.github.io/vial-web/) supports WebHID and Web Bluetooth when those APIs are available in the browser.

USB and Bluetooth edit the same configuration on the keyboard. Disconnect the Vial+ Bluetooth session before opening an editing session over USB. The keyboard continues to support standard Vial over USB.

## Build from source

Use Python 3.12.

```sh
python -m pip install -r requirements.txt
python src/main/python/main.py
```

To build a desktop package on the current platform:

```sh
python -m pip install pyinstaller==6.22.3
python -m PyInstaller Vial.spec
```

Vial+ is based on [Vial GUI](https://github.com/vial-kb/vial-gui) and licensed under the [GNU GPL](COPYING).
