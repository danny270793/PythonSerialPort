"""Random text, sent as bytes and read back one character at a time, comes back unchanged."""

import random
import unittest
from unittest import mock

from serialport import SerialPort
from support import FakeSerial

# Characters with 1, 2, 3 and 4 bytes in UTF-8, plus the line ending.
ALPHABET = 'abc xyz 0123 ñ é € 😀 \n'


class RoundTripTest(unittest.TestCase):
    def test_random_utf8_text_reads_back_character_by_character(self):
        rnd = random.Random(42)
        for _ in range(300):
            text = ''.join(rnd.choice(ALPHABET) for _ in range(rnd.randrange(0, 40)))
            with self.subTest(text=text):
                fake = FakeSerial(incoming=text.encode('utf-8'))
                with mock.patch('serialport.port.Serial', return_value=fake):
                    port = SerialPort('/dev/ttyUSB0', timeout=0)
                    read = ''.join(iter(port.read, ''))
                self.assertEqual(read, text)

    def test_random_utf8_lines_read_back_as_lines(self):
        rnd = random.Random(7)
        for _ in range(200):
            lines = [''.join(rnd.choice(ALPHABET.replace('\n', '')) for _ in range(rnd.randrange(1, 12)))
                     for _ in range(rnd.randrange(1, 5))]
            payload = ''.join(line + '\n' for line in lines)
            with self.subTest(payload=payload):
                fake = FakeSerial(incoming=payload.encode('utf-8'))
                with mock.patch('serialport.port.Serial', return_value=fake):
                    port = SerialPort('/dev/ttyUSB0', timeout=0)
                    got = [port.read_line() for _ in lines]
                self.assertEqual(got, [line + '\n' for line in lines])

    def test_random_text_written_is_the_utf8_bytes(self):
        rnd = random.Random(3)
        for _ in range(200):
            text = ''.join(rnd.choice(ALPHABET) for _ in range(rnd.randrange(0, 20)))
            with self.subTest(text=text):
                fake = FakeSerial()
                with mock.patch('serialport.port.Serial', return_value=fake):
                    port = SerialPort('/dev/ttyUSB0')
                    port.write(text)
                self.assertEqual(b''.join(fake.written), text.encode('utf-8'))


if __name__ == '__main__':
    unittest.main()
