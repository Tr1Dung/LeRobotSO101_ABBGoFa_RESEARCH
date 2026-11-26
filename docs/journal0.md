# Journal 0: SO101 + ACT project, full record (18 Oct to 26 Nov 2026)

Project: imitation learning on the LeRobot SO-101 arm. Teleoperate with the leader arm to record pick-and-place demos, train an ACT policy, and deploy it on the follower.
Purpose of this journal: one place that records every problem met, what was tried, what fixed it, and what is still open, so the first project can be finalised before moving on to the SO101 + GoFa work (journal1, journal2).

Accuracy note: Claude did not watch the arm. Arm behaviour (bowing, throwing, gripping) is as reported by Big Daddy. Numbers come from the logs and screenshots he shared. Items marked "not verified" were not checked against LeRobot v0.6.1.

---

## 1. Setup

| Item | Value |
|---|---|
| Robot | LeRobot SO-101 follower + leader (equipment from the lecturer) |
| Task | Pick up the object and place it in a transparent cup (dataset task text says "bowl"; ignore it, ACT does not read the text) |
| Datasets | `tr1dung/so101_pickplace` (30 episodes); `tr1dung/so101_pickplace_50ep_20261021_124940` (50 episodes, used for training) |
| Recording | 30 fps, 640x480, two cameras: `top` and `wrist`; episodes about 19.9 s (598 frames) |
| Demo style | Gripper turned horizontal during the task so the wrist camera looks at the floor; every episode ends with the gripper opening over the cup |
| Policy | ACT, LeRobot v0.6.1 |
| Models | `tr1dung/act_so101_pickplace` and `tr1dung/act_so101_pickplace_50ep_20261021_124940` (both trained on the 50-episode dataset; 207 MB weights) |
| Training | Google Colab, T4 GPU, 20,000 steps, batch 8 |
| Deployment PC | Ubuntu, ThinkPad P14s Gen 6 AMD, CPU only (no NVIDIA GPU) |
| Arm port | `/dev/ttyACM0` |
| Calibration ID | `my_awesome_follower_arm` (file: `~/.cache/huggingface/lerobot/calibration/robots/so_follower/my_awesome_follower_arm.json`) |
| Cameras (confirmed 27 Oct) | index 6 = top view, index 4 = wrist/gripper view |

---

## 2. Timeline

### 18 Oct: dataset uploaded, training platform chosen
- 30-episode dataset on the Hub; checked on the dataset viewer (episodes complete, state and action curves track each other).
- Chose Google Colab over Hugging Face Jobs for the first runs (interactive, free T4, enough for ACT).

### 21 Oct: 50-episode dataset recorded and uploaded
- A Colab guide written for this dataset had a Hugging Face **write token pasted in plain text**. It must be revoked (see open items).

### 21-25 Oct: Colab install problems (Problem 1)
### 25 Oct: training finished
- 20,000/20,000 steps in 25 min 49 s (about 12.9 steps/s). Model, config and pre/post-processors uploaded to the Hub.

### 27 Oct: first deployments on the arm (Problems 2-8)
### Between 27 Oct and 26 Nov: retrained, arm "bows" violently (Problem 9)
### 26 Nov: analysis of jerky motion and finalisation (Problem 10)

---

## 3. Problems, causes and fixes

### Problem 1: `lerobot-train` would not start on Colab
- **Symptoms:**
  - `cannot import name 'FqnToConfig' from 'torchao.quantization'` (raised through `diffusers`, triggered by LeRobot importing the FastWAM policy).
  - `cannot import name 'apply_multimodal_rotary_pos_emb' from 'transformers...qwen2_5_vl'` (triggered by the WALL-OSS policy).
- **Cause:** at start-up LeRobot imports every policy, including large ones (FastWAM, WALL-OSS, GR00T) that ACT never uses. Their dependencies (`diffusers`, `torchao`, `transformers`) did not match the versions Colab had installed. Claude's early advice to upgrade `torchao`/`diffusers` made it worse.
- **What did not work:** upgrading packages; a clean runtime with the latest `main`; checking out tag `v0.6.1` on its own (GR00T still pulled in `diffusers` → `torchao`).
- **Fix that worked:** LeRobot `v0.6.1` + `pip uninstall -y torchao`, then restart the session. Training ran.
- **Note:** `pip install -e ".[train, dataset]"` warns that v0.6.1 has no `train` extra; harmless here.
- **Lesson:** follow the official notebook, pin a release tag, and do not upgrade packages blindly. Remove packages the policy does not need.

### Problem 2: wrong deployment command
- **Cause:** Claude first gave `lerobot-record` for deployment (it is for recording demos) and guessed flags.
- **Fix:** use `lerobot-rollout --strategy.type=base` as in the LeRobot docs. `--task` replaces `--dataset.single_task`; no eval dataset needed in base mode.
- **Lesson:** check commands with `--help` on the installed version before running them on hardware.

### Problem 3: camera indices guessed, then swapped
- **Cause:** Claude used indices 0 and 2 without checking. The real cameras are 4 and 6. Some runs had `top` and `wrist` swapped, so the policy received the wrong image in each input.
- **Fix:** saved one frame from each camera with OpenCV and looked at them. **6 = top, 4 = wrist.** After correcting the mapping, the arm's behaviour changed noticeably.
- **Lesson:** confirm camera identity by looking at the frames, not by index order.

### Problem 4: calibration mismatch and overwrite
- **Symptoms:** "Mismatch between calibration values in the motor and the calibration file". Pressing Enter with robot ID `my_so101` **wrote a calibration file to the motors**.
- **Cause:** the rollout used a different robot ID (`my_so101`) from the one used when recording (`my_awesome_follower_arm`).
- **Later:** after the overload crashes, the arm was recalibrated under `my_awesome_follower_arm`. No backup of the original file had been made, so the original recording calibration cannot be compared or restored. Big Daddy reports the new file is almost the same as the old one.
- **Lesson:** always use the same robot ID as recording, and back up the calibration file before any run:
  `cp ~/.cache/huggingface/lerobot/calibration/robots/so_follower/my_awesome_follower_arm.json ~/my_awesome_follower_arm.json.bak`

### Problem 5: slow control loop on the laptop
- **Symptoms:** "Control loop is running slower than the target FPS (30 Hz)". `Device 'cuda' is not available. Switching to 'cpu'`.
- **Measured:**
  | Camera size | Loop rate |
  |---|---|
  | 640x480 | about 2.5-2.7 Hz |
  | 320x240 | about 8.6-10 Hz |
  | 160x120 | about 13 Hz |
- **Decision:** accept a slower arm for now; keep 320x240 (160x120 gave little extra speed and loses detail).
- **Correction from the cadence summary (later run):** inference mean 3.46 ms (worst 126 ms), total work mean 5.8 ms per tick, about 28.5 ms slept per tick, many ticks "slipped outside the loop body (sleep overshoot / CPU starvation while pacing)", effective cadence 28.98 Hz over 12.5 s in one run. So the model itself is fast; the slowdown is mostly timing/pacing on the laptop, and the live warnings and summary disagree. Earlier claims that "the CPU is too slow for the policy" were overstated.
- **Likely fix to try:** charger plugged in, Ubuntu power mode set to **Performance**, other apps closed. Then compare the loop rate.
- **Effect on the task:** at a low loop rate each step is bigger and the policy reacts to older images, so the arm lags. It can handle a still object but not catch a moving one.

### Problem 6: `Overload error` on motor 2 (shoulder)
- **Symptoms:** `Failed to write 'Torque_Enable' on id_=2 ... Overload error!` at shutdown, three times. Motors 3-6 stayed locked (torque on) because the shutdown aborted.
- **Fix in the moment:** support the arm, cut power, wait; joints were then free.
- **Checks done:** voltage fine; shoulder moves freely by hand.
- **Conclusion:** most likely the policy commanded targets the shoulder could not reach (fighting against the table or its own limit), not a hardware fault. Not fully proven.
- **Lesson:** keep a hand on the power switch, use short `--duration` for tests, never force joints while torque is on.

### Problem 7: arm "moves up then throws itself" repeatedly
- **Seen with:** the swapped camera mapping and the changed calibration.
- **Likely causes:** wrong camera inputs (Problem 3) and calibration differences (Problem 4) giving targets far from the arm's real pose, so it overshoots and corrects.
- **Result:** after fixing the camera mapping the behaviour changed; the throwing was replaced by failures to reach the object.

### Problem 8: wrist not horizontal, poor reach, no release
- **Symptoms:**
  - In the demos the gripper was horizontal; in the rollout the wrist did not turn horizontal.
  - Missed the object by a lot. When the object was handed to it, it gripped and swung to the cup but did not open.
- **Checks:** teleoperation with the leader worked (wrist can turn; gripper can grip). All 50 episodes show the gripper opening.
- **Likely causes (not proven):**
  1. The policy is not reaching the horizontal-wrist state where it learned to release, so the release never triggers.
  2. Different input from training: smaller images (320x240 vs 640x480 in training), slower loop, small changes in camera angle and lighting.
  3. The cup is transparent and hard to see in the top camera.
  4. Limited training (50 demos, 20,000 steps) for a three-stage task (reach, grasp, place).
- **Ideas discussed:** test at 640x480; match the scene to the demos (same cup position, lighting, camera position marked with tape); a white/matte cup would be easier to see but needs new demos with that cup.

### Problem 9: after retraining, violent up-and-down "bowing"
- Retrained with the same 50 episodes. The arm bowed up and down violently. Only one run reached the object, after a change Big Daddy thinks was the calibration.
- **Most likely:** command/position mismatch (calibration or normalisation), not ordinary jerkiness.
- **Checks still to do:**
  - The rollout log line `Loading policy from` shows the new model.
  - `train_config.json` of the new model points to the 50-episode dataset.
  - The normalisation stats come from that dataset. The LeRobot "Adding a Policy" guide warns that a normalisation mismatch trains and runs without errors but silently wrecks results.
  - Teleop test: if the follower also bows under the leader, it is calibration/hardware.
- **Do not hide it with PID tuning.**

### Problem 10: general jerky motion (26 Nov analysis)
**Top 10 causes (roughly most to least common):**
1. Action chunks played back without smoothing; target jumps between chunks.
2. Inference slower than the loop; arm waits then jumps.
3. Uneven loop timing (slipped ticks, sleep overshoot).
4. Motor P gain too high (overshoot, oscillation).
5. Motor D gain too low (not enough damping).
6. I term wind-up (sudden correction after a pause).
7. Calibration mismatch (targets at the edge of joint travel).
8. Camera lag or dropped frames (policy reacts to an old image).
9. Overloaded or stiff joint (resists, then breaks free).
10. Jittery demonstrations (policy copies the jitter).

**PID (Feetech servos):** values live in the motor firmware and LeRobot writes them on connect; they are not rollout flags. Find them with
`grep -rn "P_Coefficient\|I_Coefficient\|D_Coefficient" ~/lerobot/src/lerobot/robots/ ~/lerobot/src/lerobot/motors/`.
Lower P in small steps, raise D if shaking remains, leave I at default, one change at a time, test with `--duration=10`. Defaults for v0.6.1 not verified.

**Policy-side smoothing:** ACT temporal ensembling averages overlapping chunks. Believed to be `temporal_ensemble_coeff` (about 0.01) with `n_action_steps=1`; affordable because inference is only about 3.5 ms. Not verified as rollout overrides in v0.6.1: check `lerobot-rollout --help | grep -iE "temporal|n_action_steps"`.

**Safety cap:** if the follower config has `max_relative_target`, use it to limit how far a joint moves per step.

**Diagnostic rule agreed:** jerkiness is not automatically a policy problem.
- Smooth under teleop, jerky under policy → policy side (chunks, timing, demos). This is where the supervisor's "tips and tricks" apply.
- Jerky under teleop too → arm, gains or loop timing.
- Use the teleop result as the baseline for the paper.

---

## 4. Working commands (final versions)

Training on Colab (after `git checkout v0.6.1`, install, `pip uninstall -y torchao`, restart, `hf auth login`):
```bash
!lerobot-train \
  --dataset.repo_id=tr1dung/so101_pickplace_50ep_20261021_124940 \
  --policy.type=act \
  --output_dir=outputs/train/hf_act_record0 \
  --job_name=hf_act_training_job \
  --policy.device=cuda \
  --wandb.enable=False \
  --policy.repo_id=tr1dung/act_so101_pickplace_50ep_20261021_124940 \
  --batch_size=8 \
  --steps=20000
```

Deployment on Ubuntu:
```bash
lerobot-rollout \
  --strategy.type=base \
  --policy.path=tr1dung/act_so101_pickplace_50ep_20261021_124940 \
  --robot.type=so101_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=my_awesome_follower_arm \
  --robot.cameras="{top: {type: opencv, index_or_path: 6, width: 320, height: 240, fps: 30}, wrist: {type: opencv, index_or_path: 4, width: 320, height: 240, fps: 30}}" \
  --task="Pick up the object and place it in the bowl" \
  --duration=20
```

Camera check:
```bash
python3 -c "import cv2
for i in (4, 6):
    cap = cv2.VideoCapture(i)
    ok, frame = cap.read()
    print(i, ok)
    if ok:
        cv2.imwrite(f'cam{i}.jpg', frame)
    cap.release()"
```

---

## 5. Result (status at 26 Nov 2026)
- **Achieved:** full pipeline working end to end: teleop demos → Hub dataset → ACT training on Colab → model on the Hub → policy running on the real arm from Ubuntu.
- **Partly achieved:** the arm grips when the object is placed in the gripper and swings towards the cup.
- **Not achieved:** reliable autonomous pick and place. The arm misses the object, does not release into the cup, and the retrained model bows violently.
- **Honest assessment:** the pipeline is proven; task success is not. The remaining issues are most likely a mix of calibration/normalisation mismatch, input differences from training (image size, scene, transparent cup), loop timing on the laptop, and limited training data.

## 6. Lessons learned
1. Pin the LeRobot version and follow the official notebook; remove unused heavy dependencies rather than upgrading.
2. Keep deployment identical to recording: same robot ID and calibration, same camera mapping, same resolution, same scene.
3. Back up calibration files before every session.
4. Check every command with `--help` on the installed version.
5. Test in short runs with a hand on the power switch.
6. Use teleoperation as the baseline before blaming the policy.
7. Record numbers (loop rate, cadence summary, success out of N) and a video for every change.

## 7. Open items to finalise the project
1. **Revoke the exposed Hugging Face write token** and create a new one (if not done).
2. Back up the current calibration file.
3. Set Ubuntu power mode to Performance, re-run, and record the loop rate.
4. Teleop test (smooth pick and place with the leader) as the baseline.
5. Check the retrained model (`train_config.json`, normalisation stats, `Loading policy from` line).
6. Run 10 trials with the object at the demo start position at 640x480 and at 320x240; record success out of 10.
7. Optional: try temporal ensembling and small P/D changes, one at a time, with before/after numbers.
8. Optional: record 20-30 demos with a white or matte cup, keep the camera position marked, retrain.
9. Write up the final result for the lecturer (pipeline, numbers, failure analysis), then close this project.
