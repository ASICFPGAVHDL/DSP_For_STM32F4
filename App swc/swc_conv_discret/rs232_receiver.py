#!/usr/bin/env python3
"""RS-232 serial receiver with real-time matplotlib plotting.

Install dependencies:
    pip install pyserial matplotlib

Examples:
    # List available serial ports
    python rs232_receiver.py --list-ports

    # Receive and plot real-time numeric data (single or multi-channel)
    python rs232_receiver.py --port COM3 --baudrate 9600

    # Plot with a 500-sample rolling window and fixed Y-axis limits
    python rs232_receiver.py --port /dev/ttyUSB0 --baudrate 115200 --window 500 --ymin 0 --ymax 5

    # Console-only mode without opening a plot window
    python rs232_receiver.py --port COM3 --baudrate 9600 --no-plot

    # Receive raw binary frames (printed as hex, console-only)
    python rs232_receiver.py --port /dev/ttyUSB0 --baudrate 115200 --mode raw
"""

from __future__ import annotations

import argparse
import queue
import re
import sys
import threading
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import serial
import serial.tools.list_ports


BYTESIZE_MAP = {
    5: serial.FIVEBITS,
    6: serial.SIXBITS,
    7: serial.SEVENBITS,
    8: serial.EIGHTBITS,
}

PARITY_MAP = {
    "N": serial.PARITY_NONE,
    "E": serial.PARITY_EVEN,
    "O": serial.PARITY_ODD,
    "M": serial.PARITY_MARK,
    "S": serial.PARITY_SPACE,
}

STOPBITS_MAP = {
    1.0: serial.STOPBITS_ONE,
    1.5: serial.STOPBITS_ONE_POINT_FIVE,
    2.0: serial.STOPBITS_TWO,
}

# Matches either "label=12.34" / "label: 12.34" or standalone numbers like "-3.14e-2".
LABELED_NUMBER_RE = re.compile(
    r"([A-Za-z_][A-Za-z0-9_\-]*)\s*[:=]\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)"
)
PLAIN_NUMBER_RE = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")


def list_available_ports() -> None:
    """Print all detected serial ports on the system."""
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("No serial ports found.")
        return

    print("Available serial ports:")
    for port in ports:
        print(f"  {port.device} - {port.description}")


def format_line(timestamp: str, payload: str) -> str:
    """Format a received line with a timestamp."""
    return f"[{timestamp}] {payload}"


def parse_numeric_values(line: str) -> list[tuple[str, float]]:
    """Extract (label, float_value) pairs from an incoming RS-232 text line.

    Supports formats such as:
      - "24.5" -> [("CH1", 24.5)]
      - "12.3, 45.6, 78.9" -> [("CH1", 12.3), ("CH2", 45.6), ("CH3", 78.9)]
      - "temp=24.5, volt=3.31" -> [("temp", 24.5), ("volt", 3.31)]
    """
    labeled = LABELED_NUMBER_RE.findall(line)
    if labeled:
        return [(name, float(val)) for name, val in labeled]

    plain = PLAIN_NUMBER_RE.findall(line)
    if plain:
        return [(f"CH{idx + 1}", float(val)) for idx, val in enumerate(plain)]

    return []


def open_serial_port(
    port: str,
    baudrate: int,
    bytesize: int,
    parity: str,
    stopbits: float,
    timeout: float,
) -> serial.Serial:
    """Create and configure a pyserial Serial instance."""
    ser = serial.Serial(
        port=port,
        baudrate=baudrate,
        bytesize=BYTESIZE_MAP[bytesize],
        parity=PARITY_MAP[parity],
        stopbits=STOPBITS_MAP[stopbits],
        timeout=timeout,
        xonxoff=False,
        rtscts=False,
        dsrdtr=False,
    )
    ser.reset_input_buffer()
    return ser


def receive_rs232_console(
    port: str,
    baudrate: int = 9600,
    bytesize: int = 8,
    parity: str = "N",
    stopbits: float = 1.0,
    timeout: float = 1.0,
    mode: str = "line",
    chunk_size: int = 64,
    log_file: Path | None = None,
) -> None:
    """Open an RS-232 port and print incoming data to the console."""
    log_handle = log_file.open("a", encoding="utf-8") if log_file else None

    try:
        with open_serial_port(port, baudrate, bytesize, parity, stopbits, timeout) as ser:
            stopbits_str = int(stopbits) if stopbits.is_integer() else stopbits
            print(
                f"Listening on {ser.port} "
                f"({baudrate} {bytesize}{parity}{stopbits_str}, mode={mode})... "
                "Press Ctrl+C to stop."
            )

            while True:
                if mode == "line":
                    raw_bytes = ser.readline()
                    if not raw_bytes:
                        continue
                    text = raw_bytes.decode("utf-8", errors="replace").rstrip("\r\n")
                    output = format_line(datetime.now().strftime("%H:%M:%S.%f")[:-3], text)
                else:
                    raw_bytes = ser.read(chunk_size)
                    if not raw_bytes:
                        continue
                    hex_str = " ".join(f"{b:02X}" for b in raw_bytes)
                    output = format_line(
                        datetime.now().strftime("%H:%M:%S.%f")[:-3],
                        f"({len(raw_bytes)} bytes) {hex_str}",
                    )

                print(output, flush=True)
                if log_handle:
                    log_handle.write(output + "\n")
                    log_handle.flush()

    except serial.SerialException as exc:
        print(f"Serial error on {port}: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nStopped listening. Port closed.")
    finally:
        if log_handle:
            log_handle.close()


def receive_rs232_realtime_plot(
    port: str,
    baudrate: int = 115200,
    bytesize: int = 8,
    parity: str = "N",
    stopbits: float = 1.0,
    timeout: float = 0.2,
    window: int = 200,
    interval_ms: int = 50,
    ymin: float | None = None,
    ymax: float | None = None,
    log_file: Path | None = None,
    quiet: bool = False,
) -> None:
    """Receive RS-232 lines in a background thread and plot values in real time."""
    try:
        import matplotlib.pyplot as plt
        from matplotlib.animation import FuncAnimation
    except ImportError:
        print(
            "matplotlib is required for real-time plotting. Install it with:\n"
            "    pip install matplotlib",
            file=sys.stderr,
        )
        sys.exit(1)

    data_queue: queue.Queue[tuple[float, list[tuple[str, float]]]] = queue.Queue()
    stop_event = threading.Event()
    error_holder: list[str] = []
    log_handle = log_file.open("a", encoding="utf-8") if log_file else None
    start_time = time.monotonic()

    try:
        ser = open_serial_port(port, baudrate, bytesize, parity, stopbits, timeout)
    except serial.SerialException as exc:
        if log_handle:
            log_handle.close()
        print(f"Serial error on {port}: {exc}", file=sys.stderr)
        sys.exit(1)

    stopbits_str = int(stopbits) if stopbits.is_integer() else stopbits
    print(
        f"Plotting real-time RS-232 data from {ser.port} "
        f"({baudrate} {bytesize}{parity}{stopbits_str})... "
        "Close the plot window or press Ctrl+C to stop."
    )

    def reader_loop() -> None:
        try:
            while not stop_event.is_set():
                raw_bytes = ser.readline()
                if not raw_bytes:
                    continue

                text = raw_bytes.decode("utf-8", errors="replace").rstrip("\r\n")
                output = format_line(datetime.now().strftime("%H:%M:%S.%f")[:-3], text)

                if not quiet:
                    print(output, flush=True)
                if log_handle:
                    log_handle.write(output + "\n")
                    log_handle.flush()

                parsed = parse_numeric_values(text)
                if parsed:
                    elapsed = time.monotonic() - start_time
                    data_queue.put((elapsed, parsed))
        except serial.SerialException as exc:
            error_holder.append(f"Serial error on {port}: {exc}")
            stop_event.set()

    reader_thread = threading.Thread(target=reader_loop, daemon=True)
    reader_thread.start()

    # Rolling buffers per channel: {label: (times_deque, values_deque)}
    channel_data: dict[str, tuple[deque[float], deque[float]]] = {}
    channel_lines: dict[str, object] = {}

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_title(f"RS-232 Real-Time Plot ({port} @ {baudrate} bps)")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Value")
    ax.grid(True, linestyle="--", alpha=0.5)

    if ymin is not None or ymax is not None:
        ax.set_ylim(bottom=ymin, top=ymax)

    def update(_frame: int) -> list[object]:
        updated = False
        while True:
            try:
                elapsed, parsed = data_queue.get_nowait()
            except queue.Empty:
                break

            for label, value in parsed:
                if label not in channel_data:
                    times: deque[float] = deque(maxlen=window)
                    values: deque[float] = deque(maxlen=window)
                    channel_data[label] = (times, values)
                    (line_artist,) = ax.plot([], [], label=label, linewidth=1.6)
                    channel_lines[label] = line_artist
                    ax.legend(loc="upper left")

                times, values = channel_data[label]
                times.append(elapsed)
                values.append(value)
                updated = True

        if updated:
            for label, line_artist in channel_lines.items():
                times, values = channel_data[label]
                line_artist.set_data(times, values)

            ax.relim()
            ax.autoscale_view(
                scalex=True,
                scaley=(ymin is None and ymax is None),
            )

        if stop_event.is_set() and error_holder:
            plt.close(fig)

        return list(channel_lines.values())

    def on_close(_event: object) -> None:
        stop_event.set()

    fig.canvas.mpl_connect("close_event", on_close)

    # Keep a reference to FuncAnimation so it is not garbage-collected.
    _anim = FuncAnimation(
        fig,
        update,
        interval=interval_ms,
        blit=False,
        cache_frame_data=False,
    )

    try:
        plt.tight_layout()
        plt.show()
    except KeyboardInterrupt:
        print("\nStopped plotting.")
    finally:
        stop_event.set()
        reader_thread.join(timeout=1.5)
        if ser.is_open:
            ser.close()
        if log_handle:
            log_handle.close()
        if error_holder:
            print(error_holder[0], file=sys.stderr)
            sys.exit(1)
        print("Port closed.")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Receive RS-232 serial data with optional real-time plotting."
    )
    parser.add_argument(
        "--list-ports",
        action="store_true",
        help="List available serial ports and exit.",
    )
    parser.add_argument(
        "-p",
        "--port",
        default="COM3" if sys.platform.startswith("win") else "/dev/ttyUSB0",
        help="Serial port name (default: COM3 on Windows, /dev/ttyUSB0 on Linux/macOS).",
    )
    parser.add_argument(
        "-b",
        "--baudrate",
        type=int,
        default=9600,
        help="Baud rate (default: 9600).",
    )
    parser.add_argument(
        "--bytesize",
        type=int,
        choices=sorted(BYTESIZE_MAP.keys()),
        default=8,
        help="Data bits (default: 8).",
    )
    parser.add_argument(
        "--parity",
        type=str.upper,
        choices=list(PARITY_MAP.keys()),
        default="N",
        help="Parity: N, E, O, M, S (default: N).",
    )
    parser.add_argument(
        "--stopbits",
        type=float,
        choices=sorted(STOPBITS_MAP.keys()),
        default=1.0,
        help="Stop bits: 1, 1.5, 2 (default: 1).",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=0.2,
        help="Read timeout in seconds (default: 0.2).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=("line", "raw"),
        default="line",
        help="Receive mode: 'line' for text/plot, 'raw' for hex bytes (default: line).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=64,
        help="Max bytes per read in 'raw' mode (default: 64).",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Disable real-time plotting and print to console only.",
    )
    parser.add_argument(
        "-w",
        "--window",
        type=int,
        default=200,
        help="Number of recent samples displayed on the live plot (default: 200).",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=50,
        help="Plot refresh interval in milliseconds (default: 50).",
    )
    parser.add_argument(
        "--ymin",
        type=float,
        default=None,
        help="Optional fixed lower Y-axis limit.",
    )
    parser.add_argument(
        "--ymax",
        type=float,
        default=None,
        help="Optional fixed upper Y-axis limit.",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Suppress console printing while plotting.",
    )
    parser.add_argument(
        "-l",
        "--log-file",
        type=Path,
        default=None,
        help="Optional path to save received data.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.list_ports:
        list_available_ports()
        return

    if args.no_plot or args.mode == "raw":
        receive_rs232_console(
            port=args.port,
            baudrate=args.baudrate,
            bytesize=args.bytesize,
            parity=args.parity,
            stopbits=args.stopbits,
            timeout=args.timeout,
            mode=args.mode,
            chunk_size=args.chunk_size,
            log_file=args.log_file,
        )
    else:
        receive_rs232_realtime_plot(
            port=args.port,
            baudrate=args.baudrate,
            bytesize=args.bytesize,
            parity=args.parity,
            stopbits=args.stopbits,
            timeout=args.timeout,
            window=args.window,
            interval_ms=args.interval,
            ymin=args.ymin,
            ymax=args.ymax,
            log_file=args.log_file,
            quiet=args.quiet,
        )


if __name__ == "__main__":
    main()