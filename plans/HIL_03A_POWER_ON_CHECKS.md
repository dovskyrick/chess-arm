# HIL 3A: Power-on and torque checks

Max 30 words per topic, plus commands. One-time gate before `HIL_03_LEADER_FOLLOWER_TESTS.md`. Ubuntu partition, `chess-arm` env, arms unplugged. No Hub login or cameras needed. Run from any folder: every path here is absolute or environment-based.

## 1. One-time permissions
`dialout` and `video` are empty on this box, so ports will fail. Add yourself, then log out and back in.
```bash
sudo usermod -aG dialout,video ricardo
```
```bash
id -nG   # after re-login: must list dialout video
```

## 2. Free the serial ports
`brltty` steals `/dev/ttyACM*` on Ubuntu 20.04. Remove it. `modemmanager` probes too; mask it only if a port vanishes mid-session.
```bash
sudo apt remove -y brltty
```
```bash
sudo systemctl mask ModemManager   # optional, only if a port vanishes
```

## 3. Clean shell
ROS Noetic leaks Python 3.8 into the env through `PYTHONPATH`. Unset it for every hardware command, here and in later terminals.
```bash
conda activate chess-arm
unset PYTHONPATH
```

## 4. Power sequence
Power the follower first, then the leader. Immediately after power-on both arms should be limp; a stiff joint now means torque was written earlier.
```bash
# follower switch on, wait, then leader
```

## 5. Watch the USB
Leave this running in one terminal. Plug each arm and confirm one new ttyACM appears, then note the stable by-id paths.
```bash
dmesg -w
```
```bash
ls -l /dev/serial/by-id/
```

## 6. Torque read
Arm powered, teleop not running. Reads torque and position, writes nothing, leaves torque as found. Run once per by-id path.
```bash
env -u PYTHONPATH python - /dev/serial/by-id/<arm-by-id> <<'PY'
import sys
from lerobot.motors import Motor, MotorNormMode
from lerobot.motors.feetech import FeetechMotorsBus
J = {"shoulder_pan": 1, "shoulder_lift": 2, "elbow_flex": 3,
     "wrist_flex": 4, "wrist_roll": 5, "gripper": 6}
bus = FeetechMotorsBus(sys.argv[1],
    {n: Motor(i, "sts3215", MotorNormMode.RANGE_M100_100) for n, i in J.items()})
bus.connect()
t = bus.sync_read("Torque_Enable", normalize=False)
p = bus.sync_read("Present_Position", normalize=False)
for n in J:
    print(f"{n:13} torque={t[n]} pos={p[n]:4}")
bus.disconnect(disable_torque=False)
PY
```

## 7. Expected state
Now expect `torque=0` on every joint, both arms limp. Only teleop should lock the follower; the leader must stay limp there. Anything else is wiring or port role.
No command.

## 8. Map the roles
Match each by-id path to follower or leader and write it down. Never trust bare `/dev/ttyACM0`; it swaps across reboots.
```bash
readlink -f /dev/serial/by-id/*
```

## 9. Handoff
Power down when done; HIL 3 starts cold. There the follower must lock on connect and the leader stay limp. Stop at heat, grinding, or buzzing.
No command.

## Exercises (write them yourself)
1. **Torque audit.** Extend the script to print PASS/FAIL per arm from the expected torque pattern, so power-on becomes one command.
2. **Port map file.** Store by-id path to role in a small JSON file; add a loader that refuses duplicate roles.
