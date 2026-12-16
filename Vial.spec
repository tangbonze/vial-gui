import json
import sys
from pathlib import Path

version = json.loads(Path("src/build/settings/base.json").read_text(encoding="utf-8"))["version"]

# Use the original Vial artwork for the Qt window and native package.
icon_dir = "mac" if sys.platform == "darwin" else "linux"
runtime_icon = Path("src/main/icons") / icon_dir / "256.png"

analysis = Analysis(
    ["src/main/python/main.py"],
    datas=[
        ("src/main/resources/base", "resources"),
        ("src/build/settings/base.json", "resources"),
        (str(runtime_icon), "resources"),
    ],
    hiddenimports={
        "darwin": [
            "bleak.backends.corebluetooth.adapter",
            "bleak.backends.corebluetooth.client",
            "bleak.backends.corebluetooth.scanner",
        ],
        "win32": [
            "bleak.backends.winrt.adapter",
            "bleak.backends.winrt.client",
            "bleak.backends.winrt.scanner",
        ],
    }.get(sys.platform, [
        "bleak.backends.bluezdbus.adapter",
        "bleak.backends.bluezdbus.client",
        "bleak.backends.bluezdbus.scanner",
    ]),
)
archive = PYZ(analysis.pure)
exe = EXE(
    archive, analysis.scripts, [], exclude_binaries=True,
    name="VialPlus", console=False, icon="src/main/icons/Icon.ico" if sys.platform == "win32" else None,
)
distribution = COLLECT(exe, analysis.binaries, analysis.datas, name="VialPlus")
if sys.platform == "darwin":
    app = BUNDLE(
        distribution,
        name="Vial+.app",
        bundle_identifier="org.zmk-vial.desktop",
        icon="src/main/icons/mac/Vial.icns",
        version=version,
        info_plist={
            "CFBundleDisplayName": "Vial+",
            "CFBundleVersion": version,
            "NSBluetoothAlwaysUsageDescription": "Vial+ uses Bluetooth to configure your keyboard.",
        },
    )
