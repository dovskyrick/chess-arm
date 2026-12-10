# HIL 4: Calibration walkthrough

Max 30 words per topic, plus commands. Expands topics 5–6 of `HIL_03_LEADER_FOLLOWER_TESTS.md`. Calibration is per arm, so one 7.5 V supply is enough: follower first, then leader. Commands assume the repo root.

## 1. Before you start
Clamp the base, clear 30 cm around it, keep the power plug reachable. Activate `chess-arm`, unset `PYTHONPATH`, use stable by-id ports and the same ids every time.
```bash
conda activate chess-arm
unset PYTHONPATH
```

## 2. Power one arm
Power only the arm being calibrated, with the correct 7.5 V supply. Confirm six motors and ~7.6 V before starting. Unplug the adapter before moving its barrel jack.
```bash
env -u PYTHONPATH python scripts/torque_check.py --all
```

## 3. Start the follower
`connect` briefly enables torque, then calibration disables it and asks for the middle pose. Keep hands clear during that first second.
```bash
env -u PYTHONPATH lerobot-calibrate --robot.type=so101_follower \
  --robot.port=<follower-port> --robot.id=follower_1
```

## 4. Middle pose
Move every joint to about half travel: pan centred, lift and elbow mid, wrist flex mid, gripper half open. Hold still and press Enter.
No command.

## 5. Sweep the ranges
Recording starts immediately. Move one joint at a time, slowly, stop to stop: pan, lift, elbow, wrist flex, gripper open then closed. Press Enter.
No command.

## 6. Read the table
Watch the live MIN/MAX counts. Each joint needs a wide span, roughly over 340 counts (30°); wrist roll stays 0–4095. The file saves after Enter.
```bash
ls ~/.cache/huggingface/lerobot/calibration/robots/so101_follower/
```

## 7. Calibrate the leader
Power down, move the supply to the leader, run the teleop command. Its spans should roughly match the follower's; a large mismatch means a slipping horn.
```bash
env -u PYTHONPATH lerobot-calibrate --teleop.type=so101_leader \
  --teleop.port=<leader-port> --teleop.id=leader_1
```

## 8. Reuse or redo
With a file present, Enter reuses it; type `c` then Enter to recalibrate. Reuse the same ids or you get a separate file.
No command.

## 9. Safety
Keep fingers clear while torque enables. Never lean on a joint: touch the stops lightly. Stop at grinding, buzzing, heat, or a burning smell.
No command.

## 10. Verify and record
Both files exist, both arms pass the health check, and teleop mirrors once the second supply arrives. Note date, ids, ports, ranges in `docs/lerobot-notes.md`.
```bash
ls ~/.cache/huggingface/lerobot/calibration/robots/so101_follower/ \
   ~/.cache/huggingface/lerobot/calibration/teleoperators/so101_leader/
env -u PYTHONPATH python scripts/torque_check.py --all
```

## Exercises (write them yourself)
1. **Range checker.** Read both calibration JSONs, print each joint's span in degrees, and flag spans under 30° or mismatched by more than 20°.
2. **Calibration card.** Generate the date/id/port/range block for `docs/lerobot-notes.md` from the JSON files, ready to paste.
