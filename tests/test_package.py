"""The package's public names, its version, and running it as a module."""

import contextlib
import io
import os
import re
import runpy
import sys
import unittest
from unittest import mock

import serialport
from serialport import SerialPort, SerialPortNotFoundException, SerialReadTimeoutException
from serialport import exceptions
from support import FakeSerial


class PublicNamesTest(unittest.TestCase):
    def test_all_lists_the_public_names(self):
        self.assertEqual(
            serialport.__all__,
            ['SerialPort', 'SerialPortNotFoundException', 'SerialReadTimeoutException'],
        )

    def test_public_names_are_the_implementations(self):
        self.assertIs(serialport.SerialPort, SerialPort)
        self.assertIs(serialport.SerialPortNotFoundException, exceptions.SerialPortNotFoundException)
        self.assertIs(serialport.SerialReadTimeoutException, exceptions.SerialReadTimeoutException)

    def test_author(self):
        self.assertEqual(serialport.__author__, 'Danny Vaca')

    def test_exceptions_are_exceptions(self):
        self.assertTrue(issubclass(SerialPortNotFoundException, Exception))
        self.assertTrue(issubclass(SerialReadTimeoutException, Exception))


class VersionTest(unittest.TestCase):
    def test_version_has_the_major_minor_patch_form(self):
        self.assertRegex(serialport.__version__, r'^\d+\.\d+\.\d+$')

    def test_version_is_a_plain_string_literal(self):
        # pyproject.toml reads the version with setuptools' attr lookup, which reads the source
        # text. The value must stay a plain string literal for that to work.
        import ast
        path = os.path.join(os.path.dirname(serialport.__file__), '__init__.py')
        with open(path) as source:
            tree = ast.parse(source.read())
        values = [node.value for node in tree.body
                  if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == '__version__' for t in node.targets)]
        self.assertEqual(len(values), 1)
        self.assertIsInstance(values[0], ast.Constant)
        self.assertIsInstance(values[0].value, str)


class RunAsModuleTest(unittest.TestCase):
    def test_python_m_serialport_waits_for_ok_and_sends_a_greeting(self):
        fake = FakeSerial(incoming=b'booting\r\nOK\r\n')
        output = io.StringIO()
        with mock.patch('serialport.port.Serial', side_effect=lambda **o: fake), \
                mock.patch.object(sys, 'argv', ['serialport']), contextlib.redirect_stdout(output):
            runpy.run_module('serialport.__main__', run_name='__main__')
        self.assertEqual(fake.written, [b'hello my name is danny vaca'])
        self.assertIn("'port': 'com1'", output.getvalue())


if __name__ == '__main__':
    unittest.main()
