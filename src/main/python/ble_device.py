# SPDX-License-Identifier: GPL-2.0-or-later
from ble_transport import BluetoothTransport, bluetooth_send
from protocol.keyboard_comm import Keyboard
from vial_device import VialKeyboard


class BluetoothKeyboard(VialKeyboard):
    def __init__(self, worker, device, disconnected):
        path = "ble:" + device.address
        super().__init__({"path": path, "vendor_id": 0, "product_id": 0,
                          "serial_number": device.address,
                          "product_string": device.name or device.address,
                          "manufacturer_string": ""})
        self.transport = BluetoothTransport(worker, device, lambda: disconnected(path))

    def open(self, override_json=None):
        self.transport.worker.submit(self.transport.open()).result()
        try:
            self.dev = self.transport
            self.keyboard = Keyboard(self.transport, usb_send=bluetooth_send)
            self.keyboard.reload(override_json)
        except BaseException:
            self.close()
            raise

    def close(self):
        self.transport.worker.submit(self.transport.close()).result()
        self.dev = None

    def title(self):
        return super().title() + " [Bluetooth]"

    def get_uid(self):
        # Bluetooth discovery does not probe or claim each nearby keyboard.
        return b""
