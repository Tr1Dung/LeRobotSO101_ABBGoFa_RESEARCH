"""
SO101 leader arm -> ABB GoFa over EGM (joint mode).  Task 3, simulation first.

Same EGM loop as keyboard_joint_jog.py; only the source of the target changes.

Run order (same as the keyboard script):
  1. RobotStudio: put the GoFa in your chosen HOME pose, press Start on EGM_Joint.mod
     (or start this script first: it waits for the robot's first packet).
  2. py leader_to_gofa.py --leader-port COM5 --leader-id <your calibration id>
  3. Hold the leader at the pose that should match the GoFa home, press ENTER to engage.

Offline test, no robot, no leader, no LeRobot:   py leader_to_gofa.py --selftest

Keys:  ENTER or SPACE = engage / pause (clutch). Pause freezes the GoFa; engage again
       re-references the leader to wherever it is now, so there is no jump.
       ESC = quit.

Mapping (relative, per GoFa joint):
    target[j] = base[j] + sign[j] * scale[j] * (leader[src] - leader_ref[src])
base = GoFa target at the moment of engaging, leader_ref = leader reading at that moment.
A joint with no source (None) is HELD at its base value.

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

# ----------------------------- settings ---------------------------------
PORT = 6510               # must match the UDP device (UCdevice) on the controller
SOFT_RANGE_DEG = 30.0     # each joint may move +/- this much from its home angle
MAX_SPEED_DEG_S = 30.0    # max speed of the target toward the desired value
LEADER_HZ = 100.0         # leader polling rate (background thread)
LEADER_STALE_S = 0.25     # leader data older than this -> hold last target
MIN_LOCKED_J5_DEG = 20.0  # J5 must be at least this far from 0 when held (see Safety)
GRIPPER_OPEN_ABOVE = 50.0 # leader gripper 0..100; above this counts as "open"

# GoFa joint index -> (leader source, sign, scale). None = hold the joint.
# Leader sources are the SO101 joint names (the ".pos" suffix is added when reading).
PROFILES = {
    # Alternative: J5 locked, SO101 wrist_flex drives J4 (a swing only when J5 is bent ~90 deg).
    "j5locked": [
        ("shoulder_pan", +1, 1.0),    # J1
        ("shoulder_lift", +1, 1.0),   # J2
        ("elbow_flex", +1, 1.0),      # J3
        ("wrist_flex", +1, 1.0),      # J4
        None,                         # J5 held
        ("wrist_roll", +1, 1.0),      # J6
    ],
    # DEFAULT: hold J4 (forearm roll, no SO101 equivalent); 5 GoFa joints match the 5 SO101 joints.
    "j4locked": [
        ("shoulder_pan", +1, 1.0),
        ("shoulder_lift", +1, 1.0),
        ("elbow_flex", +1, 1.0),
        None,
        ("wrist_flex", +1, 1.0),
        ("wrist_roll", +1, 1.0),
    ],
}
LEADER_JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex",
                 "wrist_flex", "wrist_roll", "gripper"]
# ------------------------------------------------------------------------


# ------------------------------ leaders ---------------------------------
class SO101Leader:
    """Thin wrapper over LeRobot's SO101 leader. Returns {joint_name: value}."""

    def __init__(self, port, leader_id):
        # Import path / config verified for lerobot 0.7.0 (so_leader; fields port, use_degrees, id).
        try:
            from lerobot.teleoperators.so101_leader import SO101Leader as L, SO101LeaderConfig as C
        except ImportError:
            from lerobot.teleoperators.so_leader import SO101Leader as L, SO101LeaderConfig as C
        cfg = C(port=port, id=leader_id, use_degrees=True)  # degrees for joints, 0..100 gripper
        self._dev = L(cfg)
        self._dev.connect(calibrate=False)  # never start an interactive calibration from here
        if not self._dev.is_calibrated:
            self._dev.disconnect()
            raise SystemExit(
                "Leader is not calibrated (or its calibration file does not match the motors). "
                "Run calibrate_leader.bat (press ENTER to reuse a saved file, or calibrate again), "
                "then start this script again.")

    def read(self):
        act = self._dev.get_action()
        return {k.removesuffix(".pos"): float(v) for k, v in act.items()}

    def close(self):
        self._dev.disconnect()


class FakeLeader:
    """Sine waves on all joints, for --selftest."""

    def __init__(self, amp=25.0):
        self.t0 = time.perf_counter()
        self.amp = amp
        self.fail = False  # set True to simulate a dead leader

    def read(self):
        if self.fail:
            raise IOError("simulated leader failure")
        t = time.perf_counter() - self.t0
        out = {n: self.amp * np.sin(2 * np.pi * 0.4 * t + i) for i, n in enumerate(LEADER_JOINTS[:5])}
        out["gripper"] = 50.0 + 50.0 * np.sin(2 * np.pi * 0.2 * t)
        return out

    def close(self):
        pass


class LeaderThread(threading.Thread):
    """Polls the leader at LEADER_HZ so a slow serial read can never delay the 4 ms EGM reply."""

    def __init__(self, leader):
        super().__init__(daemon=True)
        self.leader = leader
        self._lock = threading.Lock()
        self._latest = None
        self._stamp = 0.0
        self.error = None
        self.stop = False

    def run(self):
        period = 1.0 / LEADER_HZ
        while not self.stop:
            t0 = time.perf_counter()
            try:
                vals = self.leader.read()
                with self._lock:
                    self._latest, self._stamp = vals, time.perf_counter()
                self.error = None
            except Exception as e:  # keep running; the main loop holds the last target
                self.error = e
            time.sleep(max(0.0, period - (time.perf_counter() - t0)))

    def get(self):
        """(values or None, age in seconds)."""
        with self._lock:
            if self._latest is None:
                return None, float("inf")
            return dict(self._latest), time.perf_counter() - self._stamp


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


# --------------------------- fake robot (selftest) -----------------------
class _State:
    def __init__(self, joints):
        self.joint_angles = list(joints)


class FakeEGM:
    """Mimics the ABBRobotEGM calls used here; the 'robot' follows the target with a lag."""

    def __init__(self, home):
        self.meas = np.array(home, dtype=float)
        self.sent = []
        self._t = time.perf_counter()

    def _tick(self):
        time.sleep(0.004)
        now = time.perf_counter()
        self._dt = now - self._t
        self._t = now

    def receive_from_robot(self, timeout=1.0):
        self._tick()
        return True, _State(self.meas)

    def receive_latest(self, timeout=0.5):
        self._tick()
        if self.sent:
            self.meas += (self.sent[-1] - self.meas) * min(1.0, self._dt / 0.05)
        return True, _State(self.meas), None

    def send_to_robot(self, target):
        self.sent.append(np.array(target, dtype=float))


# ------------------------------- core loop -------------------------------
def run(egm, leader_thread, keys, profile, signs, scales, soft_range, max_speed,
        allow_singular=False, log=print, status=True):
    mapping = []
    for j, m in enumerate(PROFILES[profile]):
        mapping.append(None if m is None else (m[0], signs[j], scales[j]))

    log(f"Waiting for robot on UDP {PORT} ... (start the RAPID program)")
    while not keys.quit:
        ok, state = egm.receive_from_robot(timeout=1.0)
        if ok:
            break
    else:
        return None

    home = np.array(state.joint_angles, dtype=float)
    log("Connected. Home (start) joints [deg]:", np.round(home, 2))

    held = [j for j, m in enumerate(mapping) if m is None]
    if 4 in held and mapping[3] is not None and mapping[5] is not None \
            and abs(home[4]) < MIN_LOCKED_J5_DEG and not allow_singular:
        raise SystemExit(
            f"Refusing to start: J5 is held at {home[4]:.1f} deg, too close to 0. "
            "J4 and J6 axes coincide there (wrist singularity). Move the GoFa to a home pose "
            f"with |J5| >= {MIN_LOCKED_J5_DEG:.0f} deg, or use --profile j4locked, "
            "or pass --allow-singular if you really mean it.")

    lo, hi = home - soft_range, home + soft_range
    target = home.copy()
    base, ref = home.copy(), None
    engaged = False
    gripper_open = None
    t_prev = time.perf_counter()
    last_print = 0.0
    log("Hold the leader at the pose matching the GoFa home, then press ENTER to engage.")

    while not keys.quit:
        ok, state, _ = egm.receive_latest(timeout=0.5)
        if not ok:
            log("\n[warn] no packet from robot (RAPID stopped / EGM finished?)")
            continue
        now = time.perf_counter()
        dt = min(now - t_prev, 0.05)  # cap dt so a hiccup cannot cause a big step
        t_prev = now
        measured = np.array(state.joint_angles, dtype=float)

        leader, age = leader_thread.get()
        fresh = leader is not None and age < LEADER_STALE_S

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
            desired = base.copy()
            for j, m in enumerate(mapping):
                if m is not None:
                    src, sign, scale = m
                    desired[j] = base[j] + sign * scale * (leader[src] - ref[src])
            desired = np.clip(desired, lo, hi)
            max_step = max_speed * dt
            target = target + np.clip(desired - target, -max_step, max_step)

            g_open = leader.get("gripper", 0.0) > GRIPPER_OPEN_ABOVE
            if g_open != gripper_open:  # TODO: drive the SCHUNK digital output here
                gripper_open = g_open
                log(f"\n[gripper] leader says {'OPEN' if g_open else 'CLOSE'} (digital I/O not wired yet)")
        # not engaged, or leader stale/failed: target is simply held (retained target)

        target = np.clip(target, lo, hi)
        egm.send_to_robot(target)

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
def parse_list(s, name):
    vals = [float(x) for x in s.split(",")]
    if len(vals) != 6:
        raise SystemExit(f"--{name} needs 6 comma-separated numbers (J1..J6)")
    return vals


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
    ap.add_argument("--selftest", action="store_true", help="offline test with a fake robot and leader")
    a = ap.parse_args()

    if a.selftest:
        raise SystemExit(0 if selftest() else 1)
    if not a.leader_port or not a.leader_id:
        raise SystemExit("--leader-port and --leader-id are required (or use --selftest)")

    PORT = a.egm_port
    signs, scales = parse_list(a.signs, "signs"), parse_list(a.scales, "scales")

    from ABBRobotEGM import EGM
    leader = SO101Leader(a.leader_port, a.leader_id)
    lt = LeaderThread(leader)
    lt.start()
    keys = KeyState()
    start_keyboard_listener(keys)
    try:
        try:
            egm_obj = EGM(port=PORT)
        except OSError as e:
            raise SystemExit(
                f"UDP port {PORT} is already in use ({e}).\n"
                "Another Python is still running, e.g. keyboard_joint_jog.py or an earlier "
                "run_leader window. Close it (or end python.exe in Task Manager > Details), "
                "then start this again.")
        with egm_obj as egm:
            run(egm, lt, keys, a.profile, signs, scales, a.soft_range, a.max_speed,
                allow_singular=a.allow_singular)
    finally:
        lt.stop = True
        leader.close()


if __name__ == "__main__":
    main()
