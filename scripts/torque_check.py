#!/usr/bin/env python
"""Read-only torque and position check for an SO-101 arm.

Connects to the servo bus, prints Torque_Enable and Present_Position for every
joint, then disconnects without changing torque. Safe to run at power-on.

Usage:
    env -u PYTHONPATH python scripts/torque_check.py <port>
    env -u PYTHONPATH python scripts/torque_check.py --scan <port>

Prefer a stable path, e.g. /dev/serial/by-id/usb-1a86_USB_Single_Serial_*-if00.
Run inside the chess-arm conda env. Nothing is written to the servos.
"""

import argparse
import sys

from lerobot.motors import Motor, MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus

JOINTS = {
    "shoulder_pan": 1,
    "shoulder_lift": 2,
    "elbow_flex": 3,
    "wrist_flex": 4,
    "wrist_roll": 5,
    "gripper": 6,
}


def scan(port: str) -> int:
    found = FeetechMotorsBus.scan_port(port)
    if not found:
        print("\nNo motors answered at any baud rate.")
        print("Check the servo power supply, then reseat the daisy-chain cables.")
        return 1
    print(f"\nResponding IDs by baud rate: {found}")
    print("Expect all six IDs (1-6) on the same baud rate.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("port", help="serial port, preferably a /dev/serial/by-id path")
    parser.add_argument(
        "--scan",
        action="store_true",
        help="probe every baud rate for responding motor IDs, then exit",
    )
    args = parser.parse_args()

    if args.scan:
        return scan(args.port)

    bus = FeetechMotorsBus(
        port=args.port,
        motors={
            name: Motor(motor_id, "sts3215", MotorNormMode.RANGE_M100_100)
            for name, motor_id in JOINTS.items()
        },
    )

    try:
        bus.connect()
    except (RuntimeError, ConnectionError) as exc:
        print(f"Could not reach all six servos on {args.port}.\n", file=sys.stderr)
        print(exc, file=sys.stderr)
        print(
            "\nCheck the arm's servo power supply, then power off and reseat "
            "every daisy-chain cable. Retry with --scan to list IDs per baud rate.",
            file=sys.stderr,
        )
        if bus.is_connected:
            bus.disconnect(disable_torque=False)
        return 2

    try:
        torque = bus.sync_read("Torque_Enable", normalize=False)
        position = bus.sync_read("Present_Position", normalize=False)
        for name in JOINTS:
            print(f"{name:13} torque={torque[name]} pos={position[name]:4}")

        locked = [name for name in JOINTS if torque[name]]
        if locked:
            print(f"\nTorque enabled on: {', '.join(locked)}")
        else:
            print("\nAll joints limp (torque off).")
        return 0
    finally:
        bus.disconnect(disable_torque=False)


if __name__ == "__main__":
    sys.exit(main())
