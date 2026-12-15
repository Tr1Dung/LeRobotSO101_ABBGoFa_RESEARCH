"""MuJoCo digital twin and standalone MuJoCo backend for the ABB GoFa CRB 15000.

Two modes, sharing the same 4 ms control loop in main.py:
  - MujocoTwin: passive viewer synced kinematically to RobotStudio's measured joints
                (used in parallel mode: --mujoco <xml>).
  - MujocoEGM:  duck-typed replacement for ABBRobotEGM.EGM so main.py can drive
                MuJoCo directly without RobotStudio (--mujoco-only --mujoco <xml>).
"""

import time

import numpy as np


class _State:
    def __init__(self, joints_deg):
        self.joint_angles = list(joints_deg)


def _load_mujoco(xml_path):
    import mujoco
    import mujoco.viewer

    model = mujoco.MjModel.from_xml_path(xml_path)
    data = mujoco.MjData(model)
    if model.nkey > 0:
        mujoco.mj_resetDataKeyframe(model, data, 0)
    else:
        mujoco.mj_forward(model, data)
    if model.nu >= 6:
        data.ctrl[:6] = data.qpos[:6]
    return mujoco, model, data


class MujocoTwin:
    """Passive MuJoCo viewer synced to RobotStudio joint angles (no physics step)."""

    def __init__(self, xml_path, viewer_hz=60.0):
        mujoco, model, data = _load_mujoco(xml_path)
        self._mj = mujoco
        self.model = model
        self.data = data
        self._viewer_period = 1.0 / viewer_hz
        self._last_sync = 0.0
        self.viewer = mujoco.viewer.launch_passive(model, data)

    def update(self, joints_deg):
        self.data.qpos[:6] = np.deg2rad(joints_deg)
        self._mj.mj_forward(self.model, self.data)
        now = time.perf_counter()
        if now - self._last_sync >= self._viewer_period:
            self.viewer.sync()
            self._last_sync = now

    def is_running(self):
        return self.viewer.is_running()

    def close(self):
        try:
            self.viewer.close()
        except Exception:
            pass


class MujocoEGM:
    """Drop-in replacement for ABBRobotEGM.EGM backed by a local MuJoCo simulation.

    Uses smooth kinematic servo tracking + mj_forward instead of mj_step so
    models with placeholder inertias/collision meshes (e.g. gofa_coact.xml)
    never suffer QACC numerical explosions.
    """

    def __init__(self, xml_path, cycle_s=0.004, viewer_hz=60.0, lag_s=0.02):
        mujoco, model, data = _load_mujoco(xml_path)
        self._mj = mujoco
        self.model = model
        self.data = data
        self.cycle_s = cycle_s
        self.lag_s = lag_s
        self._viewer_period = 1.0 / viewer_hz
        self._last_sync = 0.0
        self._meas_deg = np.rad2deg(self.data.qpos[:6]).copy()
        self.viewer = mujoco.viewer.launch_passive(model, data)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def receive_from_robot(self, timeout=1.0):
        time.sleep(self.cycle_s)
        return True, _State(self._meas_deg)

    def receive_latest(self, timeout=0.5):
        time.sleep(self.cycle_s)
        if not self.viewer.is_running():
            return False, None, None
        return True, _State(self._meas_deg), None

    def send_to_robot(self, target_deg):
        target_deg = np.asarray(target_deg, dtype=float)
        alpha = min(1.0, self.cycle_s / self.lag_s) if self.lag_s > 0 else 1.0
        self._meas_deg += (target_deg - self._meas_deg) * alpha

        self.data.qpos[:6] = np.deg2rad(self._meas_deg)
        self.data.qvel[:] = 0.0
        self._mj.mj_forward(self.model, self.data)

        now = time.perf_counter()
        if now - self._last_sync >= self._viewer_period:
            self.viewer.sync()
            self._last_sync = now

    def close(self):
        try:
            self.viewer.close()
        except Exception:
            pass
