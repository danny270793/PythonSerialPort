"""Exceptions raised by the serialport package."""


class SerialPortNotFoundException(Exception):
    """No port in the list could be opened by SerialPort.find()."""


class SerialReadTimeoutException(Exception):
    """Nothing arrived on the port within the timeout."""
