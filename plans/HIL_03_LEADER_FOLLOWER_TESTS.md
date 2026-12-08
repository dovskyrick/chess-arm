# HIL 3: Leader–follower bench tests

Max 30 words per topic, plus commands. Goal: prove both arms mirror cleanly before recording any data. Written for LeRobot 0.6.1 with the `chess-arm` env active.

## 1. Preconditions
Environment built, `dialout` group live after a re-login, `brltty` removed. Arms unpowered and unplugged. A notebook open for results. Fifteen minutes, no cameras needed.

## 2. Mount both bases
Clamp both bases to the same table, same height, arms facing the same way. A tipping base ruins calibration and can snap a horn. Keep 30 cm clear.

## 3. Power and torque
Power the follower, then the leader. The leader is back-driven by hand, so its servos must feel limp. If it resists, stop and check the teleoperator config.

## 4. Stable ports
Map each arm through `/dev/serial/by-id/`, never `/dev/ttyACM0`. The numbers swap across reboots and you will eventually calibrate the wrong arm.
```bash
ls -l /dev/serial/by-id/
```

## 5. Calibrate the follower
Middle pose first, then sweep every joint to both hard stops. Read the printed range: a joint under roughly 30° of travel is loose or mis-geared, not calibrated.
```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=<follower-port> --robot.id=follower_1
```

## 6. Calibrate the leader
Same procedure, reusing the ids from your Windows/WSL run. Its ranges should roughly match the follower's. A large mismatch means a slipping horn on one arm.
```bash
lerobot-calibrate --teleop.type=so101_leader --teleop.port=<leader-port> --teleop.id=leader_1
```

## 7. First mirror check
Start teleoperation and move one joint at a time. Every follower joint must travel the same way as the leader. Wrong direction is a config sign flip, not calibration.
```bash
lerobot-teleoperate --robot.type=so101_follower --robot.port=<follower-port> --robot.id=follower_1 \
  --teleop.type=so101_leader --teleop.port=<leader-port> --teleop.id=leader_1
```

## 8. Fidelity
Hold the leader still and watch the follower settle, then trace a slow square. Jitter or lag past a few millimetres means lower `--fps` or tighten the horns.
```bash
lerobot-teleoperate ... --fps=30
```

## 9. Speed and heat
Sweep the whole workspace for two minutes. Stop at any grinding, buzzing against a stop, or warm servo cases. Cheap servos fail quietly first, then expensively.

## 10. Home-pose repeatability
Teleoperate to a marked home pose and stop; note the deviation. Repeat ten times. Any teach-and-replay plan assumes roughly a centimetre of repeatability, so measure it now.

## 11. Write it down
Record the port mapping, calibration date, per-joint ranges, and any odd joint in `docs/lerobot-notes.md`. Future you, debugging at midnight, will be grateful.

## 12. Safety
Fingers clear of the follower's path, power plug within reach, small motions for anything new. Never force a joint against a servo that is actively holding position.

## Exercises (write them yourself)
1. **Mirror audit.** Write `mirror_check.py` that reads the leader's `get_action()` and the follower's `get_observation()`, prints both joint vectors once a second, and flags any joint whose sign disagrees.
2. **Repeatability logger.** Ten times, return to a marked pose, sample the follower's joint positions, and print mean and spread per joint. Store the numbers beside the arm's id.
