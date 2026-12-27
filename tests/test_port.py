"""Opening the port, writing, and reading lines."""

import unittest
from unittest import mock

import serialport
from serialport import SerialPort, SerialReadTimeoutException
from support import FakeSerial, patch_serial


class OpenTest(unittest.TestCase):
    def test_default_baud_rate_and_timeout(self):
        with patch_serial() as serial_class:
            port = SerialPort('/dev/ttyUSB0')
        serial_class.assert_called_once_with(port='/dev/ttyUSB0', baudrate=9600, timeout=5)
        self.assertEqual((port.baud_rate, port.timeout, port.charset), (9600, 5, 'utf-8'))

    def test_custom_baud_rate_and_timeout(self):
        with patch_serial() as serial_class:
            SerialPort('COM3', baud_rate=115200, timeout=2)
        serial_class.assert_called_once_with(port='COM3', baudrate=115200, timeout=2)

    def test_timeout_zero_opens_without_a_timeout(self):
        with patch_serial() as serial_class:
            SerialPort('/dev/ttyUSB0', timeout=0)
        serial_class.assert_called_once_with(port='/dev/ttyUSB0', baudrate=9600)

    def test_custom_charset_is_kept(self):
        with patch_serial():
            port = SerialPort('/dev/ttyUSB0', charset='latin-1')
        self.assertEqual(port.charset, 'latin-1')

    def test_str_lists_the_settings(self):
        with patch_serial():
            port = SerialPort('/dev/ttyUSB0', baud_rate=4800, timeout=3)
        self.assertEqual(
            str(port),
            str({'port': '/dev/ttyUSB0', 'baud_rate': 4800, 'charset': 'utf-8', 'timeout': 3}),
        )

    def test_closing_on_delete(self):
        with patch_serial():
            port = SerialPort('/dev/ttyUSB0')
        fake = port.serial
        port.__del__()
        self.assertTrue(fake.closed)


class WriteTest(unittest.TestCase):
    def setUp(self):
        with patch_serial():
            self.port = SerialPort('/dev/ttyUSB0')
        self.fake = self.port.serial

    def test_write_encodes_with_the_charset(self):
        self.port.write('hola')
        self.assertEqual(self.fake.written, [b'hola'])

    def test_write_non_ascii_uses_utf8(self):
        self.port.write('ñ')
        self.assertEqual(self.fake.written, ['ñ'.encode('utf-8')])

    def test_write_line_adds_carriage_return_and_newline(self):
        self.port.write_line('on')
        self.assertEqual(self.fake.written, [b'on\r\n'])

    def test_write_line_of_empty_text_sends_only_the_terminator(self):
        self.port.write_line('')
        self.assertEqual(self.fake.written, [b'\r\n'])

    def test_several_writes_keep_their_order(self):
        self.port.write('a')
        self.port.write_line('b')
        self.assertEqual(self.fake.written, [b'a', b'b\r\n'])


class ReadTest(unittest.TestCase):
    def open_with(self, incoming, timeout=5):
        with patch_serial(incoming=incoming):
            return SerialPort('/dev/ttyUSB0', timeout=timeout)

    def test_read_returns_one_character(self):
        self.assertEqual(self.open_with(b'a').read(), 'a')

    def test_read_returns_characters_in_order(self):
        port = self.open_with(b'xy')
        self.assertEqual(port.read(), 'x')
        self.assertEqual(port.read(), 'y')

    def test_read_with_nothing_left_raises_a_timeout_when_timeout_is_set(self):
        with self.assertRaises(SerialReadTimeoutException):
            self.open_with(b'', timeout=5).read()

    def test_read_with_nothing_left_returns_empty_when_timeout_is_zero(self):
        self.assertEqual(self.open_with(b'', timeout=0).read(), '')

    def test_read_line_stops_at_the_newline(self):
        port = self.open_with(b'OK\nNEXT')
        self.assertEqual(port.read_line(), 'OK\n')
        self.assertEqual(port.read(), 'N')

    def test_read_line_keeps_carriage_returns(self):
        self.assertEqual(self.open_with(b'OK\r\n').read_line(), 'OK\r\n')

    def test_read_line_that_never_ends_raises_the_timeout(self):
        with self.assertRaises(SerialReadTimeoutException):
            self.open_with(b'no newline here').read_line()

    def test_read_line_with_two_lines_reads_one(self):
        self.assertEqual(self.open_with(b'one\ntwo\n').read_line(), 'one\n')


if __name__ == '__main__':
    unittest.main()
