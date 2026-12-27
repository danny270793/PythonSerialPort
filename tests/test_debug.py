"""The debug output switched by SerialPort.debug."""

import contextlib
import io
import unittest
from unittest import mock

from serialport import SerialPort
from support import patch_serial


class DebugTest(unittest.TestCase):
    def setUp(self):
        self.original = SerialPort.debug

    def tearDown(self):
        SerialPort.debug = self.original

    def capture(self, function):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            function()
        return output.getvalue()

    def test_debug_is_off_by_default(self):
        self.assertFalse(self.original)

    def test_nothing_is_printed_when_debug_is_off(self):
        SerialPort.debug = False
        with patch_serial(incoming=b'a'):
            port = SerialPort('/dev/ttyUSB0')
        self.assertEqual(self.capture(lambda: port.write('x')), '')

    def test_write_is_printed_when_debug_is_on(self):
        SerialPort.debug = True
        with patch_serial():
            port = SerialPort('/dev/ttyUSB0')
        text = self.capture(lambda: port.write('hi'))
        self.assertIn('Sending via serial', text)

    def test_write_debug_adds_a_timestamp(self):
        SerialPort.debug = True
        text = self.capture(lambda: SerialPort.write_debug('hello'))
        self.assertIn(' : hello', text)


if __name__ == '__main__':
    unittest.main()
