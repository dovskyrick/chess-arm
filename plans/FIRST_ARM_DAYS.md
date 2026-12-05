# First days with the real arms

About 30 words per topic, plus commands. Written for LeRobot 0.6.1. The goal is to see the arm grab a piece, lift it and put it down, then film it. Leave learning for later.

## 1. Order of work
- Teleoperate the follower with the leader, with no cameras and no learning.
- Map the arm's reach over the board.
- Record and replay a few demos.
- Only then: ACT, then the scripted chess mover.

## 2. Simulation: stop here
Topics 6–7 of the simulation guide, watching pretrained policies, were enough. Skip training ACT in simulation: your first ACT training will be on real demos. Come back to simulation only for experiments.

## 3. USB: four devices
- **Arms:** each controller board is a slow USB serial link, so any hub works.
- **Cameras:** these need bandwidth. Prefer a **powered USB 3 hub**, or put each camera directly on a laptop port.
- Only connect the leader when teleoperating or recording.

## 4. Getting USB into WSL
WSL doesn't see USB by default. Install `usbipd-win` on Windows, then in an **admin PowerShell** run the commands below. Run `attach` once for each device (find its bus ID in the list), and again after every reconnect.
```bash
usbipd list
```
```bash
usbipd bind --busid <BUSID>
```
```bash
usbipd attach --wsl --busid <BUSID>
```

## 5. Find the ports
In WSL, run this and unplug one arm's USB when asked. The arms show up as `/dev/ttyACM0` and `/dev/ttyACM1`. If you get "permission denied", run the second command.
```bash
lerobot-find-port
```
```bash
sudo usermod -aG dialout $USER
```
After `usermod`, restart WSL with `wsl --shutdown`.

## 6. Calibrate both arms
Calibration files are stored per computer, so calibrate even if Maker Mods already did. Give each arm a fixed `id` and always reuse it. Follow the prompts: start at the middle pose, then move every joint through its full range.
```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1
```
```bash
lerobot-calibrate --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
```

## 7. Teleoperate
This is the first real milestone. Move the leader slowly and the follower mirrors you. Clamp both bases to the table first: a tipping arm ruins calibration and your nerves.
```bash
lerobot-teleoperate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
```

## 8. Grab, lift, put down
With teleoperation, grab the pawn, lift it, and put it back down on the same square. Then move it one square. Film both. This is today's whole goal, already worth celebrating.

## 9. Map the reach
Try to reach each corner and the centre with the claw as vertical as possible. Write down which squares allow a vertical grip and which only allow a diagonal one. This map decides whether to change the board or the mount.

## 10. The diagonal-grip problem
You're right: at the far squares the claw arrives diagonally, so the piece tilts in the gripper and lands crooked. Options, cheapest first:
- Grip pieces lower, near the base.
- Release them just above the board, so they settle upright.
- Move the arm closer to the board.
- Use a smaller board (the planned 20 cm).
- Print longer fingers.

## 11. Cameras in WSL: a known risk
The default WSL kernel usually lacks webcam drivers, so cameras may not work there even through usbipd. Test with `lerobot-find-cameras opencv`. If nothing shows up, fall back to:
- (a) a native Ubuntu USB stick or dual boot (recommended);
- (b) a second, CPU-only LeRobot env on Windows, for recording only. This is untested.

## 12. Record a few episodes
Once the cameras work, record 5 short episodes of "pick the pawn, put it down". Keep them local for now. Then watch them in Rerun.
```bash
lerobot-record --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --robot.cameras="{ top: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1 \
  --dataset.repo_id=<hf_user>/chess-pick-test --dataset.single_task="pick up the pawn and put it down" \
  --dataset.num_episodes=5 --dataset.episode_time_s=20 --dataset.reset_time_s=10 --dataset.push_to_hub=false
```

## 13. Replay
Replay one episode on the follower alone, without the leader. If the arm repeats your motion well, its repeatability is good, and scripted moves will work.
```bash
lerobot-replay --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --dataset.repo_id=<hf_user>/chess-pick-test --dataset.episode=0
```

## 14. Safety
- Keep fingers out of the follower's path.
- Start every new script with slow, small motions.
- Know where the power plug is.
- If something sounds strained or hot, stop.

Servos burn out when they're blocked at full torque.

## Exercises (write them yourself)
1. **Read the leader.** Using `SO101Leader` and `SO101LeaderConfig` from `lerobot.teleoperators.so_leader`, connect to the leader arm and print `get_action()` ten times a second while you move it by hand.
2. **Reach map as data.** Write the reach map from topic 9 as a Python dict, square → `"vertical"`, `"diagonal"` or `"unreachable"`. Then print it as an 8×8 grid.
