import asyncio
import unittest

from ble_transport import BluetoothTransport, REQUEST_UUID


class MockClient:
    is_connected = True

    def __init__(self, transport):
        self.transport = transport
        self.writes = []

    async def write_gatt_char(self, uuid, frame, response):
        self.writes.append((uuid, frame, response))
        if frame[1] == 1:
            seq = frame[0]
            self.transport._receive(None, bytes((seq - 1, 0)) + b"x" * 16)
            self.transport._receive(None, bytes((seq, 0)) + b"a" * 16)
            self.transport._receive(None, bytes((seq, 0)) + b"x" * 16)
            self.transport._receive(None, bytes((seq, 1)) + b"b" * 16)


class TransportTest(unittest.IsolatedAsyncioTestCase):
    async def test_pads_request_and_reassembles_matching_response(self):
        transport = BluetoothTransport(None, None, lambda: None)
        client = transport.client = MockClient(transport)
        self.assertEqual(await transport.exchange(b"\xfe\x00"), b"a" * 16 + b"b" * 16)
        self.assertEqual(client.writes, [
            (REQUEST_UUID, b"\x01\x00\xfe" + bytes(15), True),
            (REQUEST_UUID, b"\x01\x01" + bytes(16), True),
        ])

    async def test_disconnect_cancels_pending_command(self):
        disconnected = asyncio.Event()
        transport = BluetoothTransport(None, None, disconnected.set)
        client = transport.client = MockClient(transport)

        async def interrupt(*args, **kwargs):
            transport._disconnected(client)

        client.write_gatt_char = interrupt
        with self.assertRaises(ConnectionError):
            await transport.exchange(b"\xfe\x00")
        self.assertTrue(disconnected.is_set())
        self.assertIsNone(transport.response)

    async def test_large_packets_are_rejected_before_writing(self):
        transport = BluetoothTransport(None, None, lambda: None)
        client = transport.client = MockClient(transport)
        with self.assertRaises(ValueError):
            await transport.exchange(bytes(33))
        self.assertEqual(client.writes, [])
