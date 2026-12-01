"""Fake leader and fake robot, so the control loop can be tested with no hardware."""

import time

import numpy as np

from mapping import LEADER_JOINTS


class FakeLeader:
    """Sine waves on all joints."""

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
