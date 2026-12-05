# HIL 2: Fresh Ubuntu → real arms

Max 30 words per topic, plus commands. Native Ubuntu replaces the WSL path of `FIRST_ARM_DAYS.md`: no `usbipd`, and cameras just work. Written for LeRobot 0.6.1.

## 1. Update and basic tools
Open a terminal (Ctrl+Alt+T) and get the system current, with git and the GitHub CLI.
```bash
sudo apt update && sudo apt upgrade -y && sudo apt install -y git curl gh
```

## 2. NVIDIA driver
Torch 2.11 needs driver 580 or newer. List what's available, install the 580 one (or newer), reboot, then check. Secure Boot asks for a MOK password (HIL 1, topic 10).
```bash
ubuntu-drivers list
```
```bash
sudo apt install -y nvidia-driver-580
```
```bash
nvidia-smi
```

## 3. Install Miniforge
Miniforge is conda with conda-forge as default. Accept the licence, say **yes** to initialise, then close and reopen the terminal.
```bash
curl -L -O https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
```
```bash
bash Miniforge3-Linux-x86_64.sh
```

## 4. Clone the repo
The repo is private, so log in to GitHub first. Choose HTTPS and browser login.
```bash
gh auth login
```
```bash
gh repo clone dovskyrick/chess-arm ~/chess-arm && cd ~/chess-arm
```

## 5. Create the env
Same `environment.yml` as WSL. Takes a few minutes. If CUDA prints `False`, see `env/README.md`.
```bash
conda env create -f env/environment.yml && conda activate chess-arm
```
```bash
python -c "import torch, lerobot; print(torch.__version__, torch.cuda.is_available(), lerobot.__version__)"
```

## 6. Hugging Face login
Needed later to push datasets to private Hub repos. Paste a write token from huggingface.co → Settings → Access Tokens.
```bash
hf auth login
```

## 7. Serial permissions
Let your user open the arms' serial ports, then **log out and back in**. If a port vanishes right after plugging in, `brltty` stole it: remove it.
```bash
sudo usermod -aG dialout,video $USER
```
```bash
sudo apt remove -y brltty
```

## 8. Find the ports
Plug both arms straight in. Run this and unplug one arm when asked. Expect `/dev/ttyACM0` and `/dev/ttyACM1`; note which is which.
```bash
lerobot-find-port
```

## 9. Calibrate again
Calibration is stored per computer (`~/.cache/huggingface/lerobot/calibration`), so Ubuntu needs its own. Reuse the same ids. Middle pose first, then every joint through its full range.
```bash
lerobot-calibrate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1
```
```bash
lerobot-calibrate --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
```

## 10. Teleoperate
Clamp both bases to the table. Move the leader slowly; the follower mirrors it. Then do `FIRST_ARM_DAYS.md` topics 8–10: grab, lift, reach map.
```bash
lerobot-teleoperate --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1
```

## 11. Cameras
Plug cameras into separate laptop ports or a powered USB 3 hub. This lists each camera's index and saves a test image to `outputs/`.
```bash
lerobot-find-cameras opencv
```

## 12. Record five episodes
Put the top camera's index in `index_or_path`. Keep the data local for now.
```bash
lerobot-record --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --robot.cameras="{ top: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}}" \
  --teleop.type=so101_leader --teleop.port=/dev/ttyACM1 --teleop.id=leader_1 \
  --dataset.repo_id=<hf_user>/chess-pick-test --dataset.single_task="pick up the pawn and put it down" \
  --dataset.num_episodes=5 --dataset.episode_time_s=20 --dataset.reset_time_s=10 --dataset.push_to_hub=false
```

## 13. Replay
Follower alone. A faithful replay means good repeatability, so scripted moves will work. Rerun should open natively here, no Windows workaround.
```bash
lerobot-replay --robot.type=so101_follower --robot.port=/dev/ttyACM0 --robot.id=follower_1 \
  --dataset.repo_id=<hf_user>/chess-pick-test --dataset.episode=0
```

## 14. Safety
Fingers out of the follower's path. Slow, small motions for every new script. Know where the power plug is. Strained sounds or heat: stop, blocked servos burn out.

## Exercises (write them yourself)
1. **Setup checker.** Write `check_setup.py` that prints whether CUDA works, lists `/dev/ttyACM*` and `/dev/video*` with `glob`, and warns if your user isn't in `dialout` (`os.getgroups()` + `grp`).
2. **Port by serial.** `/dev/ttyACM0` can swap between arms. List `/dev/serial/by-id/`, then write a tiny function that maps each arm's stable by-id path to `follower` or `leader`.
