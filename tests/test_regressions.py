"""Tests for three bugs. Each one fails on the code before the fix.

- read_line() looped forever when the port had nothing to give and the timeout was 0.
- read() decoded one byte at a time, so a multi-byte character such as 'ñ' raised an error.
- find() printed "no device detected" after every failed port instead of once at the end.
"""

import contextlib
import io
import unittest
from unittest import mock

from serial import serialutil
from serialport import SerialPort
from support import FakeSerial, patch_serial


class EndlessEmptyPort(FakeSerial):
    """Returns its data, then b'' forever. A loop that never stops fails here instead of hanging."""

    def __init__(self, **options):
        super().__init__(**options)
        self.reads = 0

    def read(self, size=1):
        self.reads += 1
        if self.reads > 1000:
            raise AssertionError('read_line() kept reading an empty port')
        return super().read(size)


class ReadLineWithoutDataTest(unittest.TestCase):
    def test_read_line_returns_what_it_has_when_the_port_is_empty_and_timeout_is_zero(self):
        with mock.patch('serialport.port.Serial', side_effect=lambda **o: EndlessEmptyPort(incoming=b'ab', **o)):
            port = SerialPort('/dev/ttyUSB0', timeout=0)
        self.assertEqual(port.read_line(), 'ab')

    def test_read_line_returns_empty_text_when_the_port_is_empty_and_timeout_is_zero(self):
        with mock.patch('serialport.port.Serial', side_effect=lambda **o: EndlessEmptyPort(**o)):
            port = SerialPort('/dev/ttyUSB0', timeout=0)
        self.assertEqual(port.read_line(), '')


class MultiByteCharacterTest(unittest.TestCase):
    def open_with(self, incoming, charset='utf-8'):
        with patch_serial(incoming=incoming):
            return SerialPort('/dev/ttyUSB0', charset=charset)

    def test_read_returns_a_two_byte_utf8_character(self):
        self.assertEqual(self.open_with('ñ'.encode('utf-8')).read(), 'ñ')

    def test_read_returns_a_three_byte_utf8_character(self):
        self.assertEqual(self.open_with('€'.encode('utf-8')).read(), '€')

    def test_read_line_with_multi_byte_characters(self):
        self.assertEqual(self.open_with('temperatura ñ\n'.encode('utf-8')).read_line(), 'temperatura ñ\n')

    def test_single_byte_charset_is_unchanged(self):
        self.assertEqual(self.open_with('ñ\n'.encode('latin-1'), charset='latin-1').read_line(), 'ñ\n')


class FindDebugMessageTest(unittest.TestCase):
    def setUp(self):
        self.original = SerialPort.debug

    def tearDown(self):
        SerialPort.debug = self.original

    def test_no_device_message_is_printed_once_after_all_ports_fail(self):
        SerialPort.debug = True
        failing = mock.Mock(side_effect=serialutil.SerialException('no device'))
        output = io.StringIO()
        with mock.patch('serialport.port.Serial', side_effect=failing), contextlib.redirect_stdout(output):
            with self.assertRaises(Exception):
                SerialPort.find(['/dev/ttyUSB0', '/dev/ttyUSB1', '/dev/ttyUSB2'])
        self.assertEqual(output.getvalue().count('Any serial device was detected'), 1)


if __name__ == '__main__':
    unittest.main()
