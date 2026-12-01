"""Leader -> GoFa joint mapping (pure maths, no hardware).

    target[j] = base[j] + sign[j] * scale[j] * (leader[src] - leader_ref[src])

base = GoFa target when the clutch engaged, leader_ref = leader reading at that moment.
A GoFa joint with no source (None) is held at its base value.
"""

import numpy as np

MIN_LOCKED_J5_DEG = 20.0  # J5 must be at least this far from 0 when held (wrist singularity)

# SO101 joint names; the ".pos" suffix is added by LeRobot when reading.
LEADER_JOINTS = ["shoulder_pan", "shoulder_lift", "elbow_flex",
                 "wrist_flex", "wrist_roll", "gripper"]

# GoFa joint index (J1..J6) -> (leader source, sign, scale). None = hold the joint.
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


def parse_list(s, name):
    """'1,1,-1,1,1,1' -> six floats (J1..J6)."""
    vals = [float(x) for x in s.split(",")]
    if len(vals) != 6:
        raise SystemExit(f"--{name} needs 6 comma-separated numbers (J1..J6)")
    return vals


def build_mapping(profile, signs, scales):
    """Profile + per-joint signs/scales -> list of (source, sign, scale) or None."""
    return [None if m is None else (m[0], signs[j], scales[j])
            for j, m in enumerate(PROFILES[profile])]


def desired_target(mapping, base, leader, ref):
    """Where the GoFa should be for the current leader reading (before safety limits)."""
    desired = base.copy()
    for j, m in enumerate(mapping):
        if m is not None:
            src, sign, scale = m
            desired[j] = base[j] + sign * scale * (leader[src] - ref[src])
    return desired


def check_wrist_singularity(mapping, home, allow_singular=False):
    """Refuse to start if J5 is held near 0 while J4 and J6 are both driven.

    At J5 = 0 the J4 and J6 axes coincide, so the wrist is singular.
    """
    j5_held = mapping[4] is None
    if (j5_held and mapping[3] is not None and mapping[5] is not None
            and abs(home[4]) < MIN_LOCKED_J5_DEG and not allow_singular):
        raise SystemExit(
            f"Refusing to start: J5 is held at {home[4]:.1f} deg, too close to 0. "
            "J4 and J6 axes coincide there (wrist singularity). Move the GoFa to a home pose "
            f"with |J5| >= {MIN_LOCKED_J5_DEG:.0f} deg, or use --profile j4locked, "
            "or pass --allow-singular if you really mean it.")
