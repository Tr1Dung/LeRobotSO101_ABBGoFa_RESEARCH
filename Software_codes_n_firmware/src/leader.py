"""SO101 leader arm access: LeRobot wrapper + background polling thread."""

import threading
import time

LEADER_HZ = 100.0  # leader polling rate (background thread)


class SO101Leader:
    """Thin wrapper over LeRobot's SO101 leader. read() returns {joint_name: value}.

    Joints are in degrees, gripper 0..100. Never starts an interactive calibration:
    run tools/calibrate_leader.bat first.
    """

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
