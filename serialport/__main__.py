"""Lets the package be run directly: ``python -m serialport``.

It finds the device, waits for it to print OK, then sends a greeting.
"""

from serialport import SerialPort

if __name__ == '__main__':
    arduino = SerialPort.find()
    while True:
        if arduino.read_line() == 'OK\r\n':
            break
    arduino.write('hello my name is danny vaca')
    print(arduino)
