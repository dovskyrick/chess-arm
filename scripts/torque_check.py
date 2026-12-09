#!/usr/bin/env python
"""Read-only torque and position check for an SO-101 arm.

Connects to the servo bus, prints Torque_Enable and Present_Position for every
joint, then disconnects without changing torque. Safe to run at power-on.

Usage:
    env -u PYTHONPATH python scripts/torque_check.py <port>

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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("port", help="serial port, preferably a /dev/serial/by-id path")
    args = parser.parse_args()

    bus = FeetechMotorsBus(
        port=args.port,
        motors={
            name: Motor(motor_id, "sts3215", MotorNormMode.RANGE_M100_100)
            for name, motor_id in JOINTS.items()
        },
    )
    bus.connect()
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
