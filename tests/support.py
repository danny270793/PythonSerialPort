"""Helpers for the tests: a fake serial port, so no hardware is needed.

``FakeSerial`` stands in for ``serial.Serial``. It records what was written and returns the
bytes it was given, one at a time, the way the real port does.
"""

from unittest import mock


class FakeSerial:
    def __init__(self, port=None, baudrate=None, timeout=None, incoming=b''):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.incoming = bytearray(incoming)
        self.written = []
        self.closed = False

    def read(self, size=1):
        # Like pyserial: return up to `size` bytes, or b'' when nothing is left.
        chunk = bytes(self.incoming[:size])
        del self.incoming[:size]
        return chunk

    def write(self, data):
        self.written.append(bytes(data))
        return len(data)

    def close(self):
        self.closed = True


def patch_serial(**kwargs):
    """Replaces serialport.Serial with a FakeSerial built from ``kwargs``."""
    return mock.patch('serialport.port.Serial', side_effect=lambda **options: FakeSerial(**{**options, **kwargs}))
