"""One robot finishes a floor of drywall rooms: three coats, sanding, primer. Each coat must dry first."""

import math
from itertools import permutations

RULES = ["clock", "ready", "fast", "dryer"]  # wait 24 hours, check the wall, robot twice as fast, dehumidifier
MASK = 0xFFFFFFFF


class Luck:
    """The same small random generator as in web/model.js."""

    def __init__(self, seed):
        self.s = seed * 2654435761 & MASK

    def u(self):
        self.s = self.s + 0x6D2B79F5 & MASK
        t = self.s
        t = (t ^ t >> 15) * (t | 1) & MASK
        t = (t ^ t + ((t ^ t >> 7) * (t | 61) & MASK)) & MASK
        return ((t ^ t >> 14) & MASK) / 4294967296


def place(axis, x):
    x = min(max(x, axis[0]), axis[-1])
    i = 0
    while i < len(axis) - 2 and x > axis[i + 1]:
        i += 1
    return i, (x - axis[i]) / (axis[i + 1] - axis[i])


def hours(c, temp, damp):
    """Drying time of one full coat, read between the lines of the table (on a log scale)."""
    d = c["drying"]
    (i, a), (j, b) = place(d["humidity"], damp), place(d["temp_f"], temp)
    f = lambda p, q: math.log(d["hours"][p][q])
    return math.exp((1 - a) * ((1 - b) * f(i, j) + b * f(i, j + 1)) + a * ((1 - b) * f(i + 1, j) + b * f(i + 1, j + 1)))


def floor(c, seed, n=None):
    r, out = Luck(seed), []
    for _ in range(n or c["rooms"]):
        pick = lambda lo, hi: round(lo + (hi - lo) * r.u())
        out.append({"area": pick(*c["area"]), "temp": pick(*c["temp"]), "damp": pick(*c["damp"])})
    return out


def dry_hours(c, room, dryer=False):
    damp = max(min(room["damp"], c["least"]), room["damp"] - c["dryer"]) if dryer else room["damp"]
    return hours(c, room["temp"], damp)


def run(c, rooms, rule, order=None, dryer=None, faster=1.0):
    """Returns the finishing hour, the hours the robot waited, spoiled coats and the log of all passes."""
    n, passes = len(rooms), len(c["coats"]) + 2  # coats, sanding, primer
    if rule == "fast":
        faster = 2.0
    start, end = c["shift"]
    if rule == "dryer" and dryer is None:
        dryer = max(range(n), key=lambda i: (dry_hours(c, rooms[i]), -i))
    need = [dry_hours(c, q, i == dryer) for i, q in enumerate(rooms)]
    if order is None:
        order = list(range(n))
        if rule == "dryer":
            order.sort(key=lambda i: (-need[i], i))
    rank = {i: k for k, i in enumerate(order)}
    step, free, since, dries = [0] * n, [0.0] * n, [0.0] * n, [0.0] * n
    known = [False] * n  # damp rooms that the crew has learned about
    t, wait, spoiled, at, log = float(start), 0.0, 0, None, []
    while min(step) < passes:
        left = [i for i in range(n) if step[i] < passes]
        if rule == "clock":
            i = min(left, key=lambda i: (step[i], rank[i]))
        else:
            ready = [i for i in left if free[i] <= t + 1e-9]
            i = min(ready, key=lambda i: rank[i]) if ready else min(left, key=lambda i: (free[i], rank[i]))
        work = rooms[i]["area"] / c["speed"] / faster + (c["move"] if i != at else 0.0)
        go = max(t, free[i])
        day = math.floor(go / 24)
        if go < day * 24 + start:
            go = day * 24 + start
        elif go + work > day * 24 + end:
            go = (day + 1) * 24 + start
        # waiting inside working hours
        a, b = t, go
        for d in range(math.floor(a / 24), math.floor(b / 24) + 1):
            wait += max(0.0, min(b, d * 24 + end) - max(a, d * 24 + start))
        s = step[i]
        bad = 0 < s <= len(c["coats"]) and go - since[i] < c["spoil"] * dries[i] - 1e-9
        if bad:  # the wall below was still wet: that coat has to come off and be done again
            spoiled += 1
            known[i] = True
            s -= 1
        t = go + work
        log.append([i, s, go, t, bad])
        since[i] = t
        dries[i] = need[i] * c["coats"][s] if s < len(c["coats"]) else 0.0
        free[i] = t + (c["fixed"] if rule == "clock" and s < len(c["coats"]) and not known[i] else dries[i])
        step[i], at = s + 1, i
    return {"end": t, "days": math.floor(t / 24) + 1, "wait": wait, "spoiled": spoiled, "work": sum(q[3] - q[2] for q in log), "log": log, "need": need}


def best(c, rooms):
    """Every order and every place for the dehumidifier: the plan that is ready first."""
    n = len(rooms)
    plans = ((run(c, rooms, "own", list(o), d)["end"], list(o), d) for d in range(n) for o in permutations(range(n)))
    return min(plans, key=lambda p: (round(p[0], 6), p[2], p[1]))


def average(c, rule, seeds, faster=1.0):
    got = [run(c, floor(c, s), rule, faster=faster) for s in seeds]
    return {k: sum(g[k] for g in got) / len(got) for k in ("end", "days", "wait", "spoiled", "work")}
