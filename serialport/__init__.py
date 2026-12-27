"""A serial communication library for Python. A wrapper around pyserial.

Import the public names from the package:

    from serialport import SerialPort

The implementation is in ``serialport/port.py``. Only the names listed in ``__all__``
are meant for users of the library.
"""

__version__ = "0.1.2"  # x-release-please-version
__author__ = 'Danny Vaca'

from serialport.exceptions import SerialPortNotFoundException, SerialReadTimeoutException
from serialport.port import SerialPort

__all__ = ['SerialPort', 'SerialPortNotFoundException', 'SerialReadTimeoutException']
