"""
SO101 leader arm -> ABB GoFa over EGM (joint mode).  Task 3, simulation first.

Entry point: control loop, keyboard clutch, self-test and command line.
The pieces live in small modules next to this file (see ../README.md):
  mapping.py  leader -> GoFa joint mapping and profiles
  safety.py   soft range, speed cap, stale-leader rule
  leader.py   SO101 leader (LeRobot) and its polling thread
  fakes.py    fake leader and fake robot for --selftest

Run order (same as keyboard_joint_jog.py):
  1. RobotStudio: put the GoFa in your chosen HOME pose, press Start on EGM_Joint.mod
     (or start this script first: it waits for the robot's first packet).
  2. tools\\run_leader.bat   (or: py main.py --leader-port COM8 --leader-id my_leader)
  3. Hold the leader at the pose that should match the GoFa home, press ENTER to engage.

Offline test, no robot, no leader, no LeRobot:   py main.py --selftest

Keys:  ENTER or SPACE = engage / pause (clutch). Pause freezes the GoFa; engage again
       re-references the leader to wherever it is now, so there is no jump.
       ESC = quit.

Safety:
  - Target starts at the robot's CURRENT measured joints (no jump on start).
  - Each joint limited to +/- SOFT_RANGE_DEG around the start (home) pose.
  - Target moves toward the desired value at most MAX_SPEED_DEG_S (ramp-in + leader-jump guard).
  - If the leader read fails or goes stale, the last target is held and re-sent every cycle.
  - Default profile holds J4 (forearm roll, no SO101 equivalent); J5 follows wrist_flex.
    The alternative profile j5locked (hold J5, wrist_flex -> J4) needs J5 well away from 0
    (J4 and J6 axes coincide at J5 = 0, a wrist singularity); the script refuses otherwise.
Test in RobotStudio first. On the real GoFa keep a hand on the enabling device / E-stop.
"""

import argparse
import threading
import time

import numpy as np

from fakes import FakeEGM, FakeLeader
from leader import LeaderThread, SO101Leader
from mapping import PROFILES, build_mapping, check_wrist_singularity, desired_target, parse_list
from mujoco_twin import MujocoEGM, MujocoTwin
from safety import (LEADER_STALE_S, MAX_SPEED_DEG_S, SOFT_RANGE_DEG,
                    clamp, is_fresh, soft_limits, step_toward)

PORT = 6510                # must match the UDP device (UCdevice) on the controller
GRIPPER_OPEN_ABOVE = 50.0  # leader gripper 0..100; above this counts as "open"


# ------------------------------- keys -----------------------------------
class KeyState:
    def __init__(self):
        self.toggle_requested = False
        self.quit = False

    def press(self, k):
        if k in ("enter", "space"):
            self.toggle_requested = True
        elif k == "esc":
            self.quit = True


def start_keyboard_listener(keys):
    from pynput import keyboard  # lazy import so --selftest runs headless

    def name(key):
        if key == keyboard.Key.enter:
            return "enter"
        if key == keyboard.Key.space:
            return "space"
        if key == keyboard.Key.esc:
            return "esc"
        return None

    listener = keyboard.Listener(on_press=lambda k: keys.press(name(k)))
    listener.daemon = True
    listener.start()
    return listener


# ------------------------------- core loop -------------------------------
def run(egm, leader_thread, keys, profile, signs, scales, soft_range, max_speed,
        allow_singular=False, twin=None, log=print, status=True):
    mapping = build_mapping(profile, signs, scales)

    log(f"Waiting for robot on UDP {PORT} ... (start the RAPID program)")
    while not keys.quit:
        ok, state = egm.receive_from_robot(timeout=1.0)
        if ok:
            break
    else:
        return None

    home = np.array(state.joint_angles, dtype=float)
    log("Connected. Home (start) joints [deg]:", np.round(home, 2))

    check_wrist_singularity(mapping, home, allow_singular)

    lo, hi = soft_limits(home, soft_range)
    target = home.copy()
    base, ref = home.copy(), None
    engaged = False
    gripper_open = None
    t_prev = time.perf_counter()
    last_print = 0.0
    log("Hold the leader at the pose matching the GoFa home, then press ENTER to engage.")

    while not keys.quit:
        if twin is not None and not twin.is_running():
            log("\nMuJoCo viewer closed.")
            break
        ok, state, _ = egm.receive_latest(timeout=0.5)
        if not ok:
            if hasattr(egm, "viewer") and not egm.viewer.is_running():
                log("\nMuJoCo viewer closed.")
                break
            log("\n[warn] no packet from robot (RAPID stopped / EGM finished?)")
            continue
        now = time.perf_counter()
        dt = min(now - t_prev, 0.05)  # cap dt so a hiccup cannot cause a big step
        t_prev = now
        measured = np.array(state.joint_angles, dtype=float)

        leader, age = leader_thread.get()
        fresh = leader is not None and is_fresh(age)

        if keys.toggle_requested:
            keys.toggle_requested = False
            if engaged:
                engaged = False
                log("\nPAUSED: GoFa holds its target. Press ENTER to re-engage.")
            elif fresh:
                engaged, base, ref = True, target.copy(), dict(leader)
                log("\nENGAGED: leader reference captured, GoFa follows.")
            else:
                log("\n[warn] no fresh leader data, cannot engage yet.")

        if engaged and fresh:
            desired = clamp(desired_target(mapping, base, leader, ref), lo, hi)
            target = step_toward(target, desired, max_speed, dt)

            g_open = leader.get("gripper", 0.0) > GRIPPER_OPEN_ABOVE
            if g_open != gripper_open:  # TODO: drive the SCHUNK digital output here
                gripper_open = g_open
                log(f"\n[gripper] leader says {'OPEN' if g_open else 'CLOSE'} (digital I/O not wired yet)")
        # not engaged, or leader stale/failed: target is simply held (retained target)

        target = clamp(target, lo, hi)
        egm.send_to_robot(target)
        if twin is not None:
            twin.update(measured)

        if status and now - last_print > 0.1:
            tag = "ENG" if engaged and fresh else ("STALE" if engaged else "PAUSE")
            print("\r", tag, "target:", np.array2string(target, precision=1, suppress_small=True),
                  " meas:", np.array2string(measured, precision=1, suppress_small=True),
                  end="", flush=True)
            last_print = now
    log("\nQuit.")
    return home


# ------------------------------- selftest --------------------------------
def selftest():
    home = np.array([10.0, -20.0, 40.0, 30.0, 60.0, 15.0])
    egm = FakeEGM(home)
    leader = FakeLeader(amp=60.0)  # big motion on purpose: must hit the soft range and speed cap
    lt = LeaderThread(leader)
    lt.start()
    keys = KeyState()
    signs, scales = [1, 1, 1, 1, 1, 1], [1.0] * 6
    soft, vmax = 30.0, 30.0

    fail_win = {}

    def script():
        time.sleep(0.5); keys.toggle_requested = True            # engage
        time.sleep(3.0); leader.fail = True                       # kill the leader
        time.sleep(LEADER_STALE_S + 0.2); fail_win["a"] = len(egm.sent)   # window after it went stale
        time.sleep(0.6); fail_win["b"] = len(egm.sent)
        leader.fail = False                                       # recover
        time.sleep(1.5); keys.toggle_requested = True             # pause
        time.sleep(0.5); keys.quit = True
    threading.Thread(target=script, daemon=True).start()

    run(egm, lt, keys, "j4locked", signs, scales, soft, vmax, log=lambda *a: None, status=False)
    lt.stop = True

    T = np.array(egm.sent)
    steps = np.abs(np.diff(T, axis=0)).max()
    checks = {
        "J4 held exactly at home": np.allclose(T[:, 3], home[3]),
        "all joints inside soft range": bool(np.all(np.abs(T - home) <= soft + 1e-9)),
        "first packets equal home (no jump at start)": np.allclose(T[:20], home),
        "max step per cycle <= vmax*0.05": steps <= vmax * 0.05 + 1e-9,
        "moved when engaged": np.abs(T - home).max() > 10.0,
        "final pause freezes the target": np.allclose(T[-5:], T[-1]),
    }
    n = len(T)
    w = T[fail_win["a"]:fail_win["b"]]
    checks["target held while leader failed (stale)"] = len(w) > 50 and np.allclose(w, w[0])

    # singular wrist: J5 held at ~0 with J4 and J6 both driven must be refused
    try:
        run(FakeEGM([0, 0, 0, 0, 5.0, 0]), LeaderThread(FakeLeader()), KeyState(), "j5locked",
            signs, scales, soft, vmax, log=lambda *a: None, status=False)
        checks["j5locked refuses J5 near 0 (singular wrist)"] = False
    except SystemExit:
        checks["j5locked refuses J5 near 0 (singular wrist)"] = True
    # default profile must NOT refuse a J5-near-0 home (no singularity when J4 is held)
    try:
        e2 = FakeEGM([0, 0, 0, 0, 5.0, 0]); k2 = KeyState()
        threading.Timer(0.3, lambda: setattr(k2, "quit", True)).start()
        run(e2, LeaderThread(FakeLeader()), k2, "j4locked", signs, scales, soft, vmax,
            log=lambda *a: None, status=False)
        checks["j4locked accepts J5 near 0"] = True
    except SystemExit:
        checks["j4locked accepts J5 near 0"] = False

    for k, v in checks.items():
        print(("PASS  " if v else "FAIL  ") + k)
    print(f"packets sent: {n}, max single step: {steps:.3f} deg")
    return all(checks.values())


# --------------------------------- main ----------------------------------
def main():
    global PORT
    ap = argparse.ArgumentParser(description="SO101 leader -> ABB GoFa over EGM")
    ap.add_argument("--leader-port", help="COM port of the SO101 leader, e.g. COM5")
    ap.add_argument("--leader-id", help="LeRobot calibration id of the leader")
    ap.add_argument("--profile", choices=list(PROFILES), default="j4locked")
    ap.add_argument("--signs", default="1,1,1,1,1,1", help="per GoFa joint J1..J6, +1 or -1")
    ap.add_argument("--scales", default="1,1,1,1,1,1", help="per GoFa joint J1..J6")
    ap.add_argument("--soft-range", type=float, default=SOFT_RANGE_DEG)
    ap.add_argument("--max-speed", type=float, default=MAX_SPEED_DEG_S)
    ap.add_argument("--egm-port", type=int, default=PORT)
    ap.add_argument("--allow-singular", action="store_true")
    ap.add_argument("--mujoco", metavar="XML", help="path to MuJoCo XML model for digital twin")
    ap.add_argument("--mujoco-only", action="store_true", help="drive MuJoCo without RobotStudio/EGM")
    ap.add_argument("--selftest", action="store_true", help="offline test with a fake robot and leader")
    a = ap.parse_args()

    if a.selftest:
        raise SystemExit(0 if selftest() else 1)
    if not a.leader_port or not a.leader_id:
        raise SystemExit("--leader-port and --leader-id are required (or use --selftest)")
    if a.mujoco_only and not a.mujoco:
        raise SystemExit("--mujoco-only requires --mujoco <path/to/model.xml>")

    PORT = a.egm_port
    signs, scales = parse_list(a.signs, "signs"), parse_list(a.scales, "scales")

    leader = SO101Leader(a.leader_port, a.leader_id)
    lt = LeaderThread(leader)
    lt.start()
    keys = KeyState()
    start_keyboard_listener(keys)
    twin = None
    try:
        if a.mujoco_only:
            egm_obj = MujocoEGM(a.mujoco)
        else:
            from ABBRobotEGM import EGM
            try:
                egm_obj = EGM(port=PORT)
            except OSError as e:
                raise SystemExit(
                    f"UDP port {PORT} is already in use ({e}).\n"
                    "Another Python is still running, e.g. keyboard_joint_jog.py or an earlier "
                    "run_leader window. Close it (or end python.exe in Task Manager > Details), "
                    "then start this again.")
            if a.mujoco:
                twin = MujocoTwin(a.mujoco)

        with egm_obj as egm:
            run(egm, lt, keys, a.profile, signs, scales, a.soft_range, a.max_speed,
                allow_singular=a.allow_singular, twin=twin)
    finally:
        if twin is not None:
            twin.close()
        lt.stop = True
        leader.close()


if __name__ == "__main__":
    main()
