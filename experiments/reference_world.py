"""The reference 4x4 world and its route-bonus bases, shared by RQ2, the pilot and the tests.

Two bases. "easy": sharpening helps (the modal behaviour is correct).
"trap": bumping a wall at the start is the modal action, so the modal trajectory
is wrong, sharpening hurts and only a genuinely different pi1 can win.

Formerly `experiments/phase1_rq1.py`; older plans and notes use that name. It first held the
RQ1 prototype's labels. They used the old sign rule and tempered state paths, not
trajectories (blueprint D1, D2), so they were removed. RQ1 labels come from `pilot_rq1.py`.
"""
from capsplit.worlds import GridWorld, policy_from_routes

WORLD = GridWorld(n=4, start=(0, 0), goal=(3, 3), H=6, walls=frozenset({(1, 1)}))
R_COMMON = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3)]
R_MID = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3)]
R_RARE = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (3, 2), (3, 3)]
ROUTES = [R_COMMON, R_MID, R_RARE]


def lg(common, mid, rare):
    return policy_from_routes(WORLD, ROUTES, [common, mid, rare])


def trap(common, mid, rare, stay=3.0, first=0.95):
    """Routes with per-step bonuses, but the start state is a trap: bumping a wall
    (up/left leave the agent in place) is the modal action, so the most likely
    *trajectory* is the incorrect stay-at-start path and sharpening in either
    family concentrates on it."""
    logits = lg(common, mid, rare)
    logits[WORLD.start] = [stay, first, 0.0, first]  # up, down, left, right
    return logits
