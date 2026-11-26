# Research plan: ACT vs pi0.5 on an industrial robot (ABB GoFa)

Living document: update it when a decision changes. History of how decisions were made is in the journals (journal2 = 26 Nov 2026).

## High-level requirements (from Big Daddy, 26 Nov 2026)
**From Sim to Real:** Python <-> ABB GoFa (RobotStudio) || Python <-> MuJoCo || Python <-> real GoFa.
1. Teleoperate the ABB GoFa with the SO leader arm.
2. Train policies and roll out autonomous operation on the GoFa.
3. Evaluate ACT vs pi0.5 on the ABB robot.
4. Improve the policies to match or surpass state-of-the-art benchmarks.

Problem Statement
Research question: using demos collected by teleoperating the GoFa with an SO101 leader arm, how do pi0.5 and ACT compare in success rate, generalisation and failure recovery, and how far can policy improvements ("tips and tricks") close the gap to state-of-the-art results?

## Goal
A research paper reporting the success rates of a task-specific imitation-learning policy (ACT) and a pretrained vision-language-action model (pi0.5) on an industrial cobot: ABB GoFa CRB 15000, controlled through EGM, with demos collected by teleoperation from an SO101 leader arm.

## Resources
- Real GoFa: full access (hardware setup still to do).
- Deployment PC: Ryzen AI laptop, RTX 3070 Ti (8 GB): enough for ACT (and SmolVLA), not for pi0.5. Can be updated later to a RTX 3090 with 16GB of ram.
- Training: Google Colab A100.
- Time: about 2.5 months from late Nov 2026 to Jan 31.

## Plan (decided 26 Nov 2026)
1. Teleoperation from the leader arm to the GoFa, sim to real (RobotStudio first, MuJoCo, then the real robot).
2. Set up hardware: cameras (fixed positions), objects, gripper and its control.
3. Record demonstrations: 200 demos for the dataset.
4. Train ACT on the 3070 Ti / Colab, roll it out on the GoFa, and note the performance (using the evaluation protocol below).
5. Use the ACT results to ask the supervisor for an RTX 3090 (24 GB: enough for pi0.5 inference). Then fine-tune pi0.5 (Colab A100), deploy it, record its performance and compare with ACT.
6. Improve the policies (supervisor's "tips and tricks" on an existing model) to match or surpass existing state-of-the-art models.
7. Write up both results.

Before step 4: write the evaluation protocol (below) and use the teleop result as the baseline.

## Dataset rules (record once, usable by both policies)
- Task text on every episode (pi0.5 uses it; ACT ignores it).
- Fixed camera positions and resolution for the whole study.
- Record joint angles (J1-J6) + gripper state; actions = joint targets + gripper.
- Target 200 demos (earlier estimate was 100+; ACT may need only 50); both policies train on the same set.
- pi0.5 needs quantile normalisation stats (LeRobot has a conversion command).

## Evaluation protocol (write down before testing ACT, reuse unchanged for pi0.5)
- One fixed task with a written success rule (task not chosen yet).
- 20+ trials per policy, fixed object start positions.
- Generalisation tests: moved objects, changed lighting.
- Same safety layer for both: interpolation to EGM's 4 ms cycle, joint limits, speed cap.
- Log each failure: type (grasp slip, wrong target, stuck/repeating, collision) and whether the robot recovered.
- Teleop baseline: compare against smoothness and success under direct leader teleoperation.

## pi0.5 settings for later (full fine-tune)
```
--policy.type=pi05
--policy.pretrained_path=lerobot/pi05_base
--policy.dtype=bfloat16
--policy.gradient_checkpointing=true
--policy.train_expert_only=false
--policy.freeze_vision_encoder=false
```
Install LeRobot from GitHub main with `[pi]` extras. Full fine-tune needs an A100 40 GB (about 4-8 h at batch 4). Use RTX 3090 for inference. Use RTC (Real-Time Chunking) at deployment.

## Open questions
- Which task, and what is its success rule?
- Which gripper does the GoFa have, and how is it controlled? (EGM moves joints only.)
- RobotStudio Education licence before the trial ends on 23 Dec 2026.
- MuJoCo: which GoFa model, and how does it connect to the same Python code?

## References
- SO-101 VLA benchmark (pi0.5, Wall-X, ACT, SmolVLA; failure and recovery analysis): https://arxiv.org/abs/2606.08881
- LeRobot hardware guide (GPU needs per policy): https://huggingface.co/docs/lerobot/en/hardware_guide
- LeRobot pi0.5 docs: https://huggingface.co/docs/lerobot/pi05
- LeRobot "Bring your own policies": https://huggingface.co/docs/lerobot/bring_your_own_policies
