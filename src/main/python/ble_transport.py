# SPDX-License-Identifier: GPL-2.0-or-later
"""Vial transactions over the zmk-vial GATT service."""
import asyncio
from threading import Thread

from bleak import BleakAdapter, BleakClient, BleakScanner

SERVICE_UUID = "fe11a100-43dc-4c75-9946-82a12695d783"
REQUEST_UUID = "fe11a101-43dc-4c75-9946-82a12695d783"
RESPONSE_UUID = "fe11a102-43dc-4c75-9946-82a12695d783"
HID_UUID = "00001812-0000-1000-8000-00805f9b34fb"
CHUNK_SIZE = 16
PACKET_SIZE = 2 * CHUNK_SIZE


class BluetoothWorker:
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        Thread(target=self.loop.run_forever, daemon=True).start()

    def submit(self, coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, self.loop)

    async def discover(self):
        adapter = await BleakAdapter.get()
        connected = await adapter.get_connected_devices([SERVICE_UUID, HID_UUID])
        if connected:
            return connected
        return await self.scan()

    async def scan(self):
        return await BleakScanner.discover(timeout=4, service_uuids=[SERVICE_UUID, HID_UUID])


class BluetoothTransport:
    def __init__(self, worker, device, disconnected):
        self.worker = worker
        self.device = device
        self.disconnected = disconnected
        self.client = None
        self.response = None
        self.fragments = []
        self.sequence = 0

    async def open(self):
        self.client = BleakClient(self.device, disconnected_callback=self._disconnected,
                                  services=[SERVICE_UUID])
        try:
            await asyncio.wait_for(self.client.connect(), timeout=20)
            if not self.client.services.get_service(SERVICE_UUID):
                raise RuntimeError("This keyboard does not expose the ZMK Vial Bluetooth service.")
            await asyncio.wait_for(self.client.start_notify(RESPONSE_UUID, self._receive), timeout=25)
        except BaseException:
            await self.close()
            raise

    def _disconnected(self, client):
        if self.response and not self.response.done():
            self.response.set_exception(ConnectionError("The keyboard disconnected."))
        if self.client is not None:
            self.disconnected()

    def _receive(self, characteristic, frame):
        if len(frame) != CHUNK_SIZE + 2 or frame[0] != self.sequence:
            return
        if self.response and not self.response.done() and frame[1] == len(self.fragments):
            self.fragments.append(bytes(frame[2:]))
            if len(self.fragments) == 2:
                self.response.set_result(b"".join(self.fragments))

    async def exchange(self, message):
        if not self.client or not self.client.is_connected:
            raise ConnectionError("The keyboard is disconnected.")
        if len(message) > PACKET_SIZE:
            raise ValueError("Vial messages have a maximum length of 32 bytes.")
        if self.response is not None:
            raise RuntimeError("Another Bluetooth command is already pending.")

        self.sequence = (self.sequence + 1) % 256
        self.fragments = []
        self.response = asyncio.get_running_loop().create_future()
        message = message.ljust(PACKET_SIZE, b"\x00")
        try:
            async with asyncio.timeout(4):
                for index in range(2):
                    start = index * CHUNK_SIZE
                    frame = bytes((self.sequence, index)) + message[start:start + CHUNK_SIZE]
                    await self.client.write_gatt_char(REQUEST_UUID, frame, response=True)
                return await self.response
        except TimeoutError as exc:
            # A timed-out write may already have run. Never resend it automatically.
            await self.close()
            self.disconnected()
            raise RuntimeError("Bluetooth request timed out. Reconnect and read the settings back.") from exc
        finally:
            if self.response.done() and not self.response.cancelled():
                self.response.exception()
            self.response.cancel()
            self.response = None

    async def close(self):
        client, self.client = self.client, None
        if client and client.is_connected:
            try:
                await asyncio.wait_for(client.stop_notify(RESPONSE_UUID), timeout=2)
            except Exception:
                pass  # Disconnect still releases the GATT client if notifications cannot be stopped.
            await asyncio.wait_for(client.disconnect(), timeout=5)


def bluetooth_send(transport, message, retries=1):
    return transport.worker.submit(transport.exchange(message)).result()
