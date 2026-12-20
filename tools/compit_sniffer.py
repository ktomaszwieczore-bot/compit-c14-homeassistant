#!/usr/bin/env python3
# COMPIT C14: pasywny nasluch RS485, 9600 8N1.
# Wymaga pyserial. Nie wysyla zadnych bajtow na magistrale.

from __future__ import print_function
import argparse
import datetime
import os
import sys

try:
    import msvcrt
except ImportError:
    msvcrt = None


def timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]


def hex_bytes(data):
    return " ".join("{:02X}".format(b) for b in bytearray(data))


def main():
    parser = argparse.ArgumentParser(description="Pasywny nasluch COMPIT C14 (9600 8N1).")
    parser.add_argument("port", nargs="?", help="np. COM6")
    args = parser.parse_args()
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        print("Brakuje pyserial. Wykonaj: py -m pip install pyserial")
        return 2

    port = args.port
    if not port:
        ports = list(list_ports.comports())
        if not ports:
            print("Nie wykryto portow COM. Podlacz adapter USB-RS485.")
            return 2
        print("Dostepne porty:")
        for p in ports:
            print("  {} - {}".format(p.device, p.description))
        port = input("Wpisz port (np. COM6): ").strip()
        if not port:
            return 2

    filename = "compit_{}.txt".format(datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3])
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    markers = dict(zip("0123", ["NANO: bieg 0", "NANO: bieg 1", "NANO: bieg 2", "NANO: bieg 3"]))
    markers.update({"w": "NANO: wlaczenie wietrzenia", "s": "NANO: wylaczenie wietrzenia",
                    "p": "R810: pompa wlaczona", "o": "R810: pompa wylaczona",
                    "a": "NANO: automatyczne zakonczenie wietrzenia", "m": "Znacznik testu"})
    print("Port: {}, 9600 8N1; tylko odbior.".format(port))
    print("Log: {}".format(path))
    print("Znaczniki (Windows): 0-3=bieg, W/S=wietrzenie ON/OFF, A=auto OFF, P/O=pompa ON/OFF, M=znacznik.")
    print("Zatrzymanie: Ctrl+C lub Q.")

    buf = bytearray()
    first_time = None
    try:
        # timeout wyznacza granice porcji; zapisujemy takze krotkie
        # fragmenty i sklejone porcje, bez odrzucania nieznanych bajtow.
        with serial.Serial(port=port, baudrate=9600, bytesize=serial.EIGHTBITS,
                           parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
                           timeout=0.025, xonxoff=False, rtscts=False,
                           dsrdtr=False) as ser, open(path, "x", encoding="utf-8") as log:
            def emit(line):
                log.write(line + "\n")
                log.flush()
                print(line)

            def flush_data():
                if buf:
                    emit("{} | {}".format(first_time, hex_bytes(buf)))
                    del buf[:]

            emit("# {} | COMPIT C14 | {} | 9600 8N1 | RX ONLY".format(
                datetime.datetime.now().isoformat(" "), port))
            try:
                while True:
                    data = ser.read(1)
                    if data:
                        if not buf:
                            first_time = timestamp()
                        buf.extend(data)
                        available = ser.in_waiting
                        if available:
                            buf.extend(ser.read(available))
                        if len(buf) >= 4096:
                            flush_data()
                    else:
                        flush_data()

                    if msvcrt is not None and msvcrt.kbhit():
                        key = msvcrt.getwch().lower()
                        if key == "q":
                            break
                        if key in markers:
                            flush_data()
                            emit("{} | >>> {}".format(timestamp(), markers[key]))
            except KeyboardInterrupt:
                pass
            finally:
                flush_data()
                emit("# {} | KONIEC NASLUCHU".format(timestamp()))
    except (serial.SerialException, OSError) as exc:
        print("Blad: {}".format(exc))
        return 1
    print("Zapisano: {}".format(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
