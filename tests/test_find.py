"""Finding a connected device among the candidate ports."""

import unittest
from unittest import mock

from serial import serialutil
from serialport import SerialPort, SerialPortNotFoundException


def fails_for(*bad_ports):
    """A stand-in for serial.Serial that opens every port except the ones listed as bad."""
    def opener(port, baudrate, **options):
        if port in bad_ports:
            raise serialutil.SerialException(f'could not open {port}')
        return mock.Mock(port=port, baudrate=baudrate)
    return opener


class FindTest(unittest.TestCase):
    def test_returns_the_first_port_that_opens(self):
        with mock.patch('serialport.port.Serial', side_effect=fails_for('/dev/ttyUSB0')):
            port = SerialPort.find(['/dev/ttyUSB0', '/dev/ttyACM0', '/dev/ttyUSB1'])
        self.assertEqual(port.port, '/dev/ttyACM0')

    def test_uses_the_given_baud_rate(self):
        with mock.patch('serialport.port.Serial', side_effect=fails_for()) as serial_class:
            SerialPort.find(['/dev/ttyUSB0'], baud_rate=115200)
        serial_class.assert_called_once_with(port='/dev/ttyUSB0', baudrate=115200, timeout=5)

    def test_raises_when_no_port_opens(self):
        with mock.patch('serialport.port.Serial', side_effect=fails_for('/dev/ttyUSB0', '/dev/ttyUSB1')):
            with self.assertRaises(SerialPortNotFoundException):
                SerialPort.find(['/dev/ttyUSB0', '/dev/ttyUSB1'])

    def test_empty_list_uses_the_default_ports(self):
        opened = []

        def opener(port, baudrate, **options):
            opened.append(port)
            raise serialutil.SerialException('no device')

        with mock.patch('serialport.port.Serial', side_effect=opener):
            with self.assertRaises(SerialPortNotFoundException):
                SerialPort.find([])
        self.assertEqual(opened, SerialPort.windows_ports + SerialPort.linux_ports)

    def test_default_ports_include_windows_and_linux_names(self):
        self.assertIn('com3', SerialPort.windows_ports)
        self.assertIn('/dev/ttyACM0', SerialPort.linux_ports)
        self.assertIn('/dev/ttyUSB0', SerialPort.linux_ports)

    def test_not_found_error_is_an_exception(self):
        self.assertTrue(issubclass(SerialPortNotFoundException, Exception))


if __name__ == '__main__':
    unittest.main()
