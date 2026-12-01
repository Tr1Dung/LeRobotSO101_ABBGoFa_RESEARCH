"""Motion safety limits (pure maths, no hardware).

Applied every cycle before a target is sent to the robot:
  1. soft range  - each joint stays within +/- SOFT_RANGE_DEG of its home angle
  2. speed cap   - the target moves toward the desired value at most MAX_SPEED_DEG_S
  3. stale leader - if leader data is older than LEADER_STALE_S, hold the last target
"""

import numpy as np

SOFT_RANGE_DEG = 30.0     # each joint may move +/- this much from its home angle
MAX_SPEED_DEG_S = 30.0    # max speed of the target toward the desired value
LEADER_STALE_S = 0.25     # leader data older than this -> hold last target


def soft_limits(home, soft_range):
    """(lower, upper) joint limits around the home pose."""
    return home - soft_range, home + soft_range


def step_toward(target, desired, max_speed, dt):
    """Move target toward desired by at most max_speed * dt on every joint."""
    max_step = max_speed * dt
    return target + np.clip(desired - target, -max_step, max_step)


def clamp(target, lo, hi):
    return np.clip(target, lo, hi)


def is_fresh(age_s):
    """True if leader data of this age (seconds) may still be used."""
    return age_s < LEADER_STALE_S
