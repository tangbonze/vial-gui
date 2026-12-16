### vial-gui

# Docs and getting started

### Please visit [get.vial.today](https://get.vial.today/) to get started with Vial

Vial is an open-source cross-platform (Windows, Linux and Mac) GUI and a QMK fork for configuring your keyboard in real time.


![](https://get.vial.today/img/vial-win-1.png)


---


#### Releases

Visit https://get.vial.today/ to download a binary release of Vial.

#### Development

Python 3.6 is recommended (3.6 is the latest version that is officially supported by `fbs`).

Install dependencies:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

To launch the application afterwards:

```
source venv/bin/activate
fbs run
```

## ZMK Vial over Bluetooth in Vial+

This build adds a **Connect Bluetooth** button for keyboards running zmk-vial with `CONFIG_FT_VIAL_BLE=y`.
Pair the keyboard in your OS as usual, then select it from the app's Bluetooth list. The app looks for devices
that are already connected and offers a nearby scan. Its configuration changes also appear when the keyboard is
opened over USB in stock Vial. Disconnect the app's Bluetooth session before editing over USB.

### Run from source or build a package

Use Python 3.12. On Linux, run a desktop session with a working BlueZ service and Bluetooth adapter.
The packaged app requests Bluetooth access on macOS.

```sh
python -m pip install -r requirements.txt
python src/main/python/main.py
```

```sh
python -m pip install pyinstaller==6.22.3
python -m PyInstaller Vial.spec
```

The CI workflow builds separate packages for Linux x64, macOS Apple Silicon, and Windows x64.
