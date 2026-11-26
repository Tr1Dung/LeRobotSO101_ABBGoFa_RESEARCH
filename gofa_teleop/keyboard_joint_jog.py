"""
Keyboard joint jogging for ABB GoFa (or any 6-axis ABB arm) over EGM.

Built on FLo-ABB/ABB-EGM-Python:  pip install ABBRobotEGM pynput

Run order:
  1. Start the RAPID module EGM_Joint.mod on the controller (RobotStudio VC or real robot).
  2. Run:  python keyboard_joint_jog.py
     (or start this first - it simply waits for the robot's first packet)

Controls (HOLD key to move, release to stop):
    J1: q / a     J2: w / s     J3: e / d
    J4: r / f     J5: t / g     J6: y / h
    + / -   : jog speed up / down
    space   : freeze (target = current measured position)
    esc     : quit

Safety:
  - Target starts at the robot's CURRENT measured joints (no jump on start).
  - Each joint is limited to +/- SOFT_RANGE_DEG around its start angle.
  - Speed is capped at MAX_SPEED_DEG_S.
  Test in RobotStudio first. On the real GoFa keep a hand on the enabling device / E-stop.
"""

import time
import threading
import numpy as np
from ABBRobotEGM import EGM

# ----------------------------- settings ---------------------------------
PORT = 6510               # must match the UDP device (UCdevice) on the controller
SOFT_RANGE_DEG = 30.0     # each joint may move +/- this much from its start angle
START_SPEED_DEG_S = 5.0
MAX_SPEED_DEG_S = 20.0
SPEED_STEP = 2.5

KEYMAP = {  # key -> (joint index, direction)
    'q': (0, +1), 'a': (0, -1),
    'w': (1, +1), 's': (1, -1),
    'e': (2, +1), 'd': (2, -1),
    'r': (3, +1), 'f': (3, -1),
    't': (4, +1), 'g': (4, -1),
    'y': (5, +1), 'h': (5, -1),
}
# ------------------------------------------------------------------------


class KeyState:
    """Thread-safe set of currently held keys + one-shot events."""

    def __init__(self):
        self._held = set()
        self._lock = threading.Lock()
        self.speed = START_SPEED_DEG_S
        self.freeze_requested = False
        self.quit = False

    def press(self, k):
        with self._lock:
            if k in KEYMAP:
                self._held.add(k)
            elif k in ('+', '='):
                self.speed = min(MAX_SPEED_DEG_S, self.speed + SPEED_STEP)
                print(f"\nspeed = {self.speed:.1f} deg/s")
            elif k in ('-', '_'):
                self.speed = max(SPEED_STEP, self.speed - SPEED_STEP)
                print(f"\nspeed = {self.speed:.1f} deg/s")
            elif k == 'space':
                self.freeze_requested = True
            elif k == 'esc':
                self.quit = True

    def release(self, k):
        with self._lock:
            self._held.discard(k)

    def direction(self):
        """6-vector of -1/0/+1 from the keys currently held."""
        d = np.zeros(6)
        with self._lock:
            for k in self._held:
                j, s = KEYMAP[k]
                d[j] += s
        return np.clip(d, -1, 1)


def start_keyboard_listener(keys: KeyState):
    from pynput import keyboard  # imported here so the core loop can be tested headless

    def name(key):
        if isinstance(key, keyboard.KeyCode) and key.char:
            return key.char.lower()
        if key == keyboard.Key.space:
            return 'space'
        if key == keyboard.Key.esc:
            return 'esc'
        return None

    listener = keyboard.Listener(on_press=lambda k: keys.press(name(k)),
                                 on_release=lambda k: keys.release(name(k)))
    listener.daemon = True
    listener.start()
    return listener


def run(egm: EGM, keys: KeyState):
    print(f"Waiting for robot on UDP {PORT} ... (start the RAPID program)")
    while not keys.quit:
        ok, state = egm.receive_from_robot(timeout=1.0)
        if ok:
            break
    else:
        return

    start = np.array(state.joint_angles, dtype=float)
    target = start.copy()
    lo, hi = start - SOFT_RANGE_DEG, start + SOFT_RANGE_DEG
    print("Connected. Start joints [deg]:", np.round(start, 2))
    print("Hold q/a w/s e/d r/f t/g y/h to jog J1..J6, +/- speed, space freeze, esc quit\n")

    t_prev = time.perf_counter()
    last_print = 0.0
    while not keys.quit:
        ok, state, _ = egm.receive_latest(timeout=0.5)
        if not ok:
            print("\n[warn] no packet from robot (RAPID stopped / EGM finished?)")
            continue

        now = time.perf_counter()
        dt = min(now - t_prev, 0.05)  # cap dt so a hiccup can't cause a big step
        t_prev = now
        measured = np.array(state.joint_angles, dtype=float)

        if keys.freeze_requested:
            target = np.clip(measured, lo, hi)
            keys.freeze_requested = False

        target = np.clip(target + keys.direction() * keys.speed * dt, lo, hi)
        egm.send_to_robot(target)

        if now - last_print > 0.1:
            print("\rtarget:", np.array2string(target, precision=1, suppress_small=True),
                  " meas:", np.array2string(measured, precision=1, suppress_small=True),
                  f" v={keys.speed:.1f}", end="", flush=True)
            last_print = now
    print("\nQuit.")


def main():
    keys = KeyState()
    start_keyboard_listener(keys)
    with EGM(port=PORT) as egm:
        run(egm, keys)


if __name__ == "__main__":
    main()
