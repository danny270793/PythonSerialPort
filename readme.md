<div align="center">

# Serial Port

**A small Python library to read and write a serial port. It wraps pyserial, so you can talk to an Arduino or any device on a serial port in a few lines.**

![PyPI version](https://img.shields.io/pypi/v/serial-port)
![Python versions](https://img.shields.io/pypi/pyversions/serial-port)
![PyPI downloads](https://img.shields.io/pypi/dm/serial-port)
![CI](https://github.com/danny270793/PythonSerialPort/actions/workflows/tests.yml/badge.svg)
![GitHub repo size](https://img.shields.io/github/repo-size/danny270793/PythonSerialPort)
![GitHub code size in bytes](https://img.shields.io/github/languages/code-size/danny270793/PythonSerialPort)
![GitHub commit activity](https://img.shields.io/github/commit-activity/m/danny270793/PythonSerialPort)
![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/danny270793/PythonSerialPort/total)
![GitHub License](https://img.shields.io/github/license/danny270793/PythonSerialPort)
![GitHub Tag](https://img.shields.io/github/v/tag/danny270793/PythonSerialPort)
![GitHub Release](https://img.shields.io/github/v/release/danny270793/PythonSerialPort)

</div>

---

Read the lines an Arduino prints, without any `serial` boilerplate:

```python
from serialport import SerialPort

arduino = SerialPort.find()  # tries the usual port names
while True:
    print(arduino.read_line())
```

It has one dependency, `pyserial`, which is installed with it. It needs Python 3.9 or later.

## Table of contents

- [Installation](#installation)
- [Finding the device](#finding-the-device)
- [Opening a known port](#opening-a-known-port)
- [Reading and writing](#reading-and-writing)
- [Timeouts](#timeouts)
- [Errors](#errors)
- [Debugging](#debugging)
- [Good to know](#good-to-know)
- [Development](#development)
- [Releasing](#releasing)
- [License](#license)
- [Follow me](#follow-me)

## Installation

```sh
pip install serial-port
```

The package is installed under the name `serial-port`, and you import it as `serialport`.

To install a copy from this repository, see [Development](#development).

## Finding the device

`SerialPort.find()` tries each port name in turn and returns the first one that opens. Without arguments it tries the names listed in `SerialPort.windows_ports` and `SerialPort.linux_ports`.

```python
from serialport import SerialPort

arduino = SerialPort.find()
```

Pass your own list of ports, and the baud rate, when the default names do not fit:

```python
arduino = SerialPort.find(['/dev/cu.usbmodem14101', 'COM5'], baud_rate=115200)
```

If no port opens, `find()` raises `SerialPortNotFoundException`.

## Opening a known port

```python
from serialport import SerialPort

arduino = SerialPort('/dev/ttyUSB0', baud_rate=115200, timeout=5)
```

| Argument | Default | Meaning |
|---|---|---|
| `port` | required | The port name, for example `COM3` or `/dev/ttyUSB0`. |
| `baud_rate` | `9600` | The speed both sides agree on. |
| `timeout` | `5` | Seconds to wait for data. See [Timeouts](#timeouts). |
| `charset` | `'utf-8'` | How text is encoded and decoded. |

## Reading and writing

```python
from serialport import SerialPort

port = SerialPort('/dev/ttyUSB0', baud_rate=9600)

port.write('led on')        # sends the text as it is
port.write_line('led on')   # sends the text followed by \r\n

reply = port.read_line()    # reads up to and including the next \n
letter = port.read()        # reads one character
```

`write_line()` adds `\r\n` at the end, which is what most Arduino sketches expect. `read_line()` keeps the `\n` at the end of the text it returns, so strip it if you do not need it: `port.read_line().strip()`.

Characters are decoded with `charset`. A character that takes more than one byte, such as `ñ` or `€` in UTF-8, is returned whole.

## Timeouts

With a timeout, `read()` and `read_line()` wait that many seconds for data and then raise `SerialReadTimeoutException`:

```python
port = SerialPort('/dev/ttyUSB0', timeout=2)
```

With `timeout=0` the port never waits. `read()` returns `''` when nothing is waiting, and `read_line()` returns the text it has so far:

```python
port = SerialPort('/dev/ttyUSB0', timeout=0)
line = port.read_line()     # '' or a partial line if the device is slow
```

## Errors

| Exception | When it is raised |
|---|---|
| `SerialPortNotFoundException` | `find()` could not open any port. |
| `SerialReadTimeoutException` | Nothing arrived within `timeout` seconds. |

Both are subclasses of `Exception`, so you can catch them like any other error.

```python
from serialport import SerialPort, SerialReadTimeoutException

port = SerialPort('/dev/ttyUSB0', timeout=2)
try:
    line = port.read_line()
except SerialReadTimeoutException:
    print('the device did not answer')
```

## Debugging

Set `SerialPort.debug = True` to print each step: the ports tried, what is written, and what is read.

```python
from serialport import SerialPort

SerialPort.debug = True
```

## Good to know

- `find()` only tries the names in `windows_ports` and `linux_ports`. On macOS the names look like `/dev/cu.usbmodem…`, so pass them to `find()` yourself.
- A port is closed when the object is deleted, or you can close it when the program ends.
- Debug output is off by default.

## Development

Clone the repository, install it into a virtual environment, and run the tests:

```sh
git clone https://github.com/danny270793/PythonSerialPort.git
cd PythonSerialPort
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/python -m unittest discover -s tests -v
```

The tests use a fake port, so they do not need a device.

## Releasing

Releases are automatic. You do not edit the version or the changelog by hand.

1. Merge your pull requests to `master`. Use Conventional Commits, for example `feat: add a read timeout` or `fix: read multi-byte characters`. Those messages become the changelog.
2. release-please keeps a release pull request open. It bumps `__version__` and adds the changelog section.
3. Merge the release pull request. That creates the tag and the GitHub release.
4. The workflow runs the tests, builds the package and waits for approval in the `pypi` environment. Approve it, and the package is uploaded to PyPI.

## License

MIT. See [license.md](license.md).

## Follow me

[![YouTube](https://img.shields.io/badge/YouTube-%23FF0000.svg?style=for-the-badge&logo=YouTube&logoColor=white)](https://www.youtube.com/channel/UC5MAQWU2s2VESTXaUo-ysgg)
[![GitHub](https://img.shields.io/badge/github-%23121011.svg?style=for-the-badge&logo=github&logoColor=white)](https://www.github.com/danny270793/)
[![LinkedIn](https://img.shields.io/badge/linkedin-%230077B5.svg?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/danny270793)
[![Website](https://img.shields.io/badge/website-%23000000.svg?style=for-the-badge&logo=githubpages&logoColor=white)](https://danny270793.github.io/)
