# Journal 2: Session 2, Thu 26 Nov 2026

Project: SO101 leader arm teleoperating an ABB GoFa (see B.MasterManual.md for the architecture; research plan in A.ResearchPlan\research_plan.md).
Type of session: planning and research (no hardware or code work today).

## Goal for the day
Decide which learning policy to deploy on the GoFa after teleop works, and set the research direction for the remaining ~2.5 months.

## Inputs
- LeRobot docs: "Bring your own policies" guide (how a new policy is built) and the hardware guide (GPU memory per policy).
- Benchmark paper: "Benchmarking Vision-Language-Action Models on SO-101: Failure and Recovery Analysis", arXiv 2606.08881 (June 2026), https://arxiv.org/abs/2606.08881
- Own constraints: full access to the real GoFa (hardware still to set up); Ryzen AI laptop with RTX 3070 Ti (8 GB); Google Colab A100 for training; about 2.5 months.
- Supervisor's suggestion: add "tips and tricks" to an existing model rather than invent one from scratch.

## Done
- Learned how a LeRobot policy is made: config class (`PreTrainedConfig`) + policy class (`PreTrainedPolicy`) + processor factory (pre/post-processing), packaged as a `lerobot_policy_*` plugin. A "new" policy is usually a copy of the closest existing one (e.g. ACT) with changes, not written from nothing.
- Compared ACT (small task-specific imitation-learning model) with VLAs (vision-language-action models: big pretrained models such as pi0.5 and SmolVLA that also take a text instruction).
- Reviewed the SO-101 benchmark: average success pi0.5 56.25%, Wall-X 51.25%, ACT 33.75%, SmolVLA 32.5% (100 demos per task, 20 trials each). Dominant failure for every model was execution instability (grasp slips, repetition loops). pi0.5 recovered from failures best.
- Checked GPU needs: pi0.5 full fine-tune needs an A100 40 GB (about 4-8 h at batch 4); pi0.5 inference needs more than 8 GB, realistically 16-24 GB. So the 3070 Ti (8 GB) can run ACT (and SmolVLA) but not pi0.5. An RTX 3090 (24 GB) is enough for pi0.5 inference and roughly for LoRA fine-tuning.
- Worked out the pi0.5 "true" (full fine-tune) settings for later: `--policy.pretrained_path=lerobot/pi05_base`, `--policy.dtype=bfloat16`, `--policy.gradient_checkpointing=true`, `--policy.train_expert_only=false`, `--policy.freeze_vision_encoder=false`; dataset needs a task text per episode and quantile normalisation stats; install LeRobot from GitHub main with `[pi]`.

## Decisions (made by Big Daddy)
1. Deploy ACT first, once the GoFa is integrated (imitation learning from SO101-leader demos), running on the 3070 Ti.
2. Add pi0.5 after the ACT results are in, and use those results to ask the supervisor for an RTX 3090.
3. Goal: a research paper reporting success rates of both ACT and pi0.5 on an industrial robot (GoFa via EGM).

## Rules to follow so pi0.5 drops in later (from today's discussion)
- Record the dataset once, usable by both policies: task text on every episode, fixed camera positions and resolution, joint angles + gripper state.
- Aim for about 100+ demos (ACT may need only 50; pi0.5 benefits from more; both train on the same set).
- Write the evaluation protocol before testing ACT: fixed task, written success rule, 20+ trials, fixed object start positions, generalisation tests (moved objects, lighting). Reuse it unchanged for pi0.5.
- Same safety layer for both policies: interpolation to EGM's 4 ms cycle, joint limits, speed cap.
- Log every failure: type (grasp slip, wrong target, stuck/repeating, collision) and whether it recovered.

## Outputs
- This journal (journal2.md). No code or RobotStudio changes today.

## Tasks achieved
- Policy choice and research plan decided.

## Open items
- Set up the real GoFa hardware (cameras, gripper control, network/EGM port).
- Still pending from session 1: screen capture of keyboard jogging; task 3 (SO101 leader to GoFa).
- RobotStudio trial expires 23 Dec 2026: ask the lecturer for an Education licence.
- Find out which gripper the GoFa has and how it is controlled (EGM moves joints only; the gripper probably needs separate I/O).

## Next session
Continue task 3 (SO101 leader teleop of the GoFa in RobotStudio), then start the real-hardware setup.

---

## Afternoon addendum: why the SO-101 ACT policy moves jerkily

Context: ACT (50 episodes, 20,000 steps on Colab, LeRobot v0.6.1) running on the SO-101 follower with `lerobot-rollout --strategy.type=base` on the Ubuntu ThinkPad (CPU only, no NVIDIA GPU). Cameras: top = index 6, wrist = index 4, 320x240. Robot ID `my_awesome_follower_arm`. Observed: control loop about 9-13 Hz instead of the 30 Hz target, jerky motion, and after retraining a violent up-and-down "bowing" motion. Motor 2 (shoulder) has given `Overload error` on shutdown several times.

### Top 10 causes of jerky ACT motion (roughly most to least common)
1. Action chunks played back without smoothing: the target jumps where one chunk ends and the next begins.
2. Inference slower than the control loop: the arm waits, then jumps to the next target.
3. Uneven loop timing (slipped ticks, sleep overshoot): commands arrive at irregular intervals.
4. Motor P gain too high: the joint overshoots and oscillates.
5. Motor D gain too low: not enough damping, so it overshoots and corrects repeatedly.
6. Integral (I) wind-up: sudden correction after a pause.
7. Calibration mismatch: targets near the end of a joint's travel, motor fights to reach them.
8. Camera lag or dropped frames: the policy reacts to an old image.
9. Overloaded or stiff joint (friction, tight cable, weak supply): resists, then breaks free.
10. Noisy demonstrations: the policy copies jitter and hesitation from the training data.

### PID tuning (Feetech servos)
- The PID values live in the motor firmware; LeRobot writes them when it connects. They are not `lerobot-rollout` flags. Find them with:
  `grep -rn "P_Coefficient\|I_Coefficient\|D_Coefficient" ~/lerobot/src/lerobot/robots/ ~/lerobot/src/lerobot/motors/`
- P = how hard the motor pushes to the target (high = snappy but shaky; low = smooth but the shoulder can sag under gravity).
- D = damping (raise it to calm overshoot).
- I = removes steady error but causes wind-up; leave at default unless there is a steady offset.
- Method: change one value at a time, lower P in small steps (e.g. 16 -> 12 -> 8), test with `--duration=10`, raise D if shaking remains. Large changes make the arm behave differently from the demos.
- Not yet verified: the actual default values in v0.6.1 and the exact flag names for chunk smoothing (temporal ensembling, relative-target limit). Check with `lerobot-rollout --help | grep -iE "ensemble|relative|smooth|chunk"`.

### Why a slow loop hurts tracking
- At 10 Hz each step is about three times bigger than at 30 Hz, so the arm lags the target.
- The policy acts on an image that is ~100 ms old, so it aims where the object was.
- ACT learned the timing of 30 Hz demos; at a slower rate the same chunk plays out over a longer time.
- Conclusion: the arm can handle a still object but cannot catch a moving one on this laptop. Use a still object at the demo start position; moving objects need a GPU machine at ~30 Hz.

### Plan agreed (Big Daddy)
- Smooth motion needs: good setup (fixed camera angle, enough compute, solid power supply, secure joints), then lower P / higher D, I left at default, then policy-side chunk smoothing if steps remain.
- Jerkiness is not automatically a policy problem. Diagnostic test: teleoperate with the leader arm.
  - Follower smooth under teleop but jerky under the policy -> policy side (chunks, inference speed, demos). This is where the supervisor's "tips and tricks" on the policy apply.
  - Follower jerky under teleop too -> arm, gains or loop timing; policy changes will not help.
- Use the teleop result as the baseline, so the paper can show what each policy trick adds.

### Next steps
1. Run the teleop test (slow, full pick-and-place with the leader) and note which joint shakes.
2. If teleop is jerky: grep the PID values, tune P then D.
3. If teleop is smooth: look for chunk-smoothing options in `lerobot-rollout --help` and test them.
4. Keep using `--duration=10` and keep a hand on the power switch for every test.

---

## Evening addendum: GitHub setup (two repos)

Goal: keep one personal repo (main) and one copy in the research organisation.

### What we did
- Pushed the project folder to GitHub: personal repo `Tr1Dung/SO101_GOFA_RESEARCH` (private) and organisation repo `AIR-research/SO101_GOFA_RESEARCH` (private).
- Set the laptop folder's `origin` to the personal repo with two push URLs (personal + organisation), plus a separate `org` remote.
- Verified both repos on the same commit: `git ls-remote origin main` and `git ls-remote org main` both returned `4515d768912a55133616496193b8b952e656e1d5`.

### Problems and fixes
- Claude temporarily pointed GitHub Desktop's `origin` at the abandoned organisation repo `AIR-research/TriDungSpace` and pushed once (result not confirmed, so it may hold a stray copy of the files). `origin` was set back to the personal repo and the URL checked. Ask an organisation owner to delete `TriDungSpace` if it should be cleaned up.
- The personal repo briefly seemed to have disappeared from the profile page after an ownership change attempt. Later checks showed both repos exist and match. Lesson: do not use the "Transfer ownership" button, and check `git ls-remote` on each remote before drawing conclusions.
- Early `Everything up-to-date` messages were misread as a missing repo; they were correct because the repo already had the commits.
- GitHub Desktop only manages `origin`; extra remotes need PowerShell.

### Input / Output
- Input: existing commits (`Initial commit`, `Update project description in README.md`), the two repos, GitHub Desktop, PowerShell.
- Output: both repos in sync; push routine written in B.MasterManual.md section 10.

### Open items
- Test that GitHub Desktop's Push button updates both repos (compare `git ls-remote` hashes after the next commit).
- Decide with the lecturer whether the organisation copy should stay private or be shared more widely.
- Ask an organisation owner to delete `AIR-research/TriDungSpace`.
