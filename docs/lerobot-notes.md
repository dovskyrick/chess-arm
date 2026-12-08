# LeRobot notes — what actually worked

Setup log for the native Ubuntu 20.04 dual-boot box. LeRobot 0.6.1.

## Machine

- Ubuntu 20.04.6 LTS, x86_64, 229 GB disk (172 GB free)
- No NVIDIA driver installed → `torch.cuda.is_available()` is `False`. Fine for teleoperation and recording; needed later for training.
- System Python is 3.8, so the conda env is not optional.

## Env (done 2026-12-08)

Miniforge installed to `~/miniforge3`, then `conda init bash`.

```bash
curl -L -O https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p ~/miniforge3
~/miniforge3/bin/conda init bash
cd ~/Dev/chess-arm
conda env create -f env/environment.yml
```

Verified: Python 3.12.16, torch 2.11.0+cu130, lerobot 0.6.1, ffmpeg 7.1.1, OpenCV 4.14.0.
Env is ~7.9 GB.

**Gotcha:** this shell has a stray `PYTHONPATH=/opt/ros/noetic/lib/python3/dist-packages` (from ROS Noetic). It leaks Python 3.8 ROS packages into the 3.12 env. Always create the env and run jobs with it unset:

```bash
env -u PYTHONPATH lerobot-teleoperate ...
```

## Permissions (needs your sudo, not done by the agent)

Both are **one-time** settings, stored on disk:

- `usermod` edits `/etc/group` permanently. Only the *re-login* is a one-off, needed so the running session picks the group up.
- `apt remove brltty` deletes the package permanently. If a future distro upgrade pulls it back as a dependency, redo it.

`modemmanager` 1.18 is also installed and probes `ttyACM*`; if a port vanishes mid-session, mask it next.

```bash
sudo usermod -aG dialout,video $USER   # then log out and back in
sudo apt remove -y brltty              # steals /dev/ttyACM* on Ubuntu 20.04
```

## Teleoperation (the actual goal)

No GPU, no cameras, no policy involved.

```bash
lerobot-find-port                      # unplug one arm when asked
lerobot-calibrate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1
lerobot-calibrate --teleop.type=so101_leader  --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
lerobot-teleoperate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
```

Calibration lives in `~/.cache/huggingface/lerobot/calibration`, per machine, so Ubuntu needs its own even though the arms were calibrated under WSL.

Motor IDs are stored in the servos, not the computer, so `lerobot-setup-motors` is **not** needed again on this partition unless a servo is replaced.

## Worth remembering

- `/dev/ttyACM0` can swap between the two arms across reboots. Prefer `/dev/serial/by-id/...` paths.
- Clamp both bases before calibrating and before teleoperating.
