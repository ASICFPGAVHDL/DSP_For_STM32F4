# DSP_For_STM32F4
DSP on STM32F4

Digital Signal Processing (DSP) firmware and utilities for STM32F4 microcontrollers (ARM Cortex-M4 with hardware FPU and DSP extensions), including discrete convolution and real-time UART/RS-232 signal visualization.

Features

Discrete-time signal processing algorithms (e.g., discrete convolution, filtering) targeting STM32F4.

UART / RS-232 telemetry output for streaming processed samples to a host PC.

Python real-time plotter (rs232_receiver.py) for live waveform inspection.

Requirements

Hardware: STM32F4 development board and USB-to-UART/RS-232 adapter.

Firmware: STM32CubeIDE (or ARM GCC toolchain) with STM32F4 HAL / CMSIS-DSP.

Host PC: Python 3 with pyserial and matplotlib.

Quick Start

Build & Flash: Open the project in STM32CubeIDE, build, and flash to your STM32F4 board.

Install Python dependencies:

pip install pyserial matplotlib


Plot UART output in real time:

python rs232_receiver.py --port COM3 --baudrate 115200


License

MIT (or update to match your preferred license).
