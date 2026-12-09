#!/usr/bin/env python
"""Read-only health check for SO-101 arms.

Modes:
    <port>        one arm: torque and position for every joint
    --all         every connected arm: one summary line per port
    --identify    unplug/replug helper to name a cable, then test all
    --scan <port> probe every baud rate for motor IDs (silent bus)

Usage:
    env -u PYTHONPATH python scripts/torque_check.py --all
    env -u PYTHONPATH python scripts/torque_check.py --identify
    env -u PYTHONPATH python scripts/torque_check.py <port>
    env -u PYTHONPATH python scripts/torque_check.py --scan <port>

Nothing is written to the servos.
"""

import argparse
import sys
import time
from pathlib import Path

from lerobot.motors import Motor, MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus

BY_ID = Path("/dev/serial/by-id")
PORT_GLOB = "usb-1a86_USB_Single_Serial_*"
JOINTS = {
    "shoulder_pan": 1,
    "shoulder_lift": 2,
    "elbow_flex": 3,
    "wrist_flex": 4,
    "wrist_roll": 5,
    "gripper": 6,
}
VOLTAGE_ADDR = 62  # Present_Voltage, 0.1 V units on the STS3215
LOW_VOLTS = 4.8
HIGH_VOLTS = 8.4


def make_motors() -> dict[str, Motor]:
    return {
        name: Motor(motor_id, "sts3215", MotorNormMode.RANGE_M100_100)
        for name, motor_id in JOINTS.items()
    }


def serial_of(port: Path) -> str:
    return port.name.rsplit("_", 1)[-1].removesuffix("-if00")


def arm_ports() -> list[Path]:
    return sorted(BY_ID.glob(PORT_GLOB))


def read_voltages(bus: FeetechMotorsBus) -> dict[str, float]:
    """Read Present_Voltage per joint, ignoring status errors like undervoltage."""
    volts = {}
    for name, motor in bus.motors.items():
        value, comm, _ = bus._read(VOLTAGE_ADDR, 1, motor.id, raise_on_error=False)
        if bus._is_comm_success(comm):
            volts[name] = value / 10.0
    return volts


def read_arm(port: str):
    """Return (found ids, torque, position, volts, error). All reads, no writes."""
    bus = FeetechMotorsBus(port=port, motors=make_motors())
    found: dict[int, int] = {}
    torque = position = None
    volts: dict[str, float] = {}
    error = None
    try:
        try:
            bus.connect()
        except (RuntimeError, ConnectionError) as exc:
            error = str(exc).splitlines()[0]
        if bus.is_connected:
            found = bus.broadcast_ping() or {}
            volts = read_voltages(bus)
        if bus.is_connected and error is None:
            torque = bus.sync_read("Torque_Enable", normalize=False)
            position = bus.sync_read("Present_Position", normalize=False)
    finally:
        if bus.is_connected:
            bus.disconnect(disable_torque=False)
    return found, torque, position, volts, error


def scan(port: str) -> int:
    found = FeetechMotorsBus.scan_port(port)
    if not found:
        print("\nNo motors answered at any baud rate.")
        print("Check the servo power supply, then reseat the daisy-chain cables.")
        return 1
    print(f"\nResponding IDs by baud rate: {found}")
    print("Expect all six IDs (1-6) on the same baud rate.")
    return 0


def check_one(port: str) -> bool:
    found, torque, position, volts, error = read_arm(port)
    path = Path(port)
    print(f"\nPort:   {path.name}")
    print(f"Serial: {serial_of(path)}")

    if torque is None or len(found) != 6:
        ids = f" (IDs {sorted(found)})" if found else ""
        print(f"Motors: {len(volts)}/6 responding{ids}")
        if volts:
            avg = sum(volts.values()) / len(volts)
            print(f"Volts:  {avg:.1f} V average")
            if avg < LOW_VOLTS:
                print("Voltage is low; check the servo power supply and USB path.")
            elif avg > HIGH_VOLTS:
                print(f"STOP: overvoltage. Power off and fit the correct supply.")
        if error:
            print(f"Error:  {error}")
        print("Reseat the daisy-chain cables and check the power input.")
        print(f"Probe baud rates: python {sys.argv[0]} --scan {port}")
        return False

    for name in JOINTS:
        measured = f"{volts[name]:.1f}V" if name in volts else "?"
        print(f"{name:13} torque={torque[name]} pos={position[name]:4} volts={measured}")
    if volts:
        avg = sum(volts.values()) / len(volts)
        if avg < LOW_VOLTS or avg > HIGH_VOLTS:
            print(f"WARNING: {avg:.1f} V is outside the expected range.")
    locked = [name for name in JOINTS if torque[name]]
    if locked:
        print(f"Torque enabled on: {', '.join(locked)}")
    else:
        print("All joints limp (torque off).")
    return True


def check_all() -> int:
    ports = arm_ports()
    if not ports:
        print("No arm ports found under /dev/serial/by-id.")
        return 1

    rows = []
    for port in ports:
        found, torque, _, volts, _ = read_arm(str(port))
        healthy = len(found) == 6 and torque is not None
        avg = sum(volts.values()) / len(volts) if volts else 0.0
        if healthy:
            locked = [name for name in JOINTS if torque[name]]
            state = "all limp" if not locked else "LOCKED: " + ", ".join(locked)
            state += f", {avg:.1f}V"
        elif volts:
            state = f"{len(volts)}/6 responding, {avg:.1f}V"
            if avg < LOW_VOLTS:
                state += " (low voltage)"
            elif avg > HIGH_VOLTS:
                state += " (OVERVOLTAGE)"
        else:
            state = "no reply"
        rows.append((port, healthy, state))

    width = max(len(port.name) for port in ports)
    print(f"{'PORT':<{width}}  {'SERIAL':<12}  RESULT")
    for port, _, state in rows:
        print(f"{port.name:<{width}}  {serial_of(port):<12}  {state}")
    return 0 if all(healthy for _, healthy, _ in rows) else 1


def identify() -> int:
    before = set(arm_ports())
    if not before:
        print("No arm ports found. Plug at least one arm in and retry.")
        return 1

    print("Connected now:")
    for port in sorted(before):
        print(f"  {port.name}  (serial {serial_of(port)})")

    input("\nUnplug ONE arm's USB cable, then press Enter...")
    deadline = time.monotonic() + 5
    after = before
    while after == before and time.monotonic() < deadline:
        time.sleep(0.2)
        after = set(arm_ports())

    gone = before - after
    if len(gone) != 1:
        print("Could not see exactly one port disappear. Replug it and retry.")
        return 1

    port = next(iter(gone))
    print(f"\nRemoved: {port.name}")
    print(f"Serial {serial_of(port)} is the arm you just unplugged.")

    input("\nReplug that cable, then press Enter...")
    deadline = time.monotonic() + 10
    while port not in set(arm_ports()) and time.monotonic() < deadline:
        time.sleep(0.2)
    if port not in set(arm_ports()):
        print("Port has not reappeared yet; check the cable.")
        return 1

    print("Port is back. Testing both arms:")
    return check_all()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("port", nargs="?", help="serial port, preferably a /dev/serial/by-id path")
    parser.add_argument("--all", action="store_true", help="test every connected arm port")
    parser.add_argument("--identify", action="store_true", help="unplug/replug helper to name a cable")
    parser.add_argument("--scan", action="store_true", help="probe every baud rate for motor IDs")
    args = parser.parse_args()

    if args.identify:
        return identify()
    if args.all:
        return check_all()
    if args.scan:
        if not args.port:
            parser.error("--scan needs a port")
        return scan(args.port)
    if not args.port:
        parser.error("give a port, or use --all / --identify")

    return 0 if check_one(args.port) else 2


if __name__ == "__main__":
    sys.exit(main())
