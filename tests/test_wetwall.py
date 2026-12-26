import json
import subprocess
from pathlib import Path

import pytest
import yaml

from wetwall.model import RULES, average, best, dry_hours, floor, hours, run

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())
R = {r: average(C, r, range(1, 121)) for r in RULES}


def test_the_drying_table_is_read_correctly():
    assert hours(C, 70, 50) == pytest.approx(17)
    assert hours(C, 60, 90) == pytest.approx(108)
    assert 17 < hours(C, 70, 55) < 20


def test_no_coat_goes_on_before_the_wall_is_dry():
    for seed in range(1, 40):
        q = floor(C, seed)
        out, dry = run(C, q, "ready"), [0.0] * len(q)
        for i, s, go, end, bad in out["log"]:
            assert not bad and go >= dry[i] - 1e-6
            dry[i] = end + (out["need"][i] * C["coats"][s] if s < 3 else 0)


def test_the_robot_works_only_in_the_shift():
    for rule in RULES:
        for _, _, go, end, _ in run(C, floor(C, 5), rule)["log"]:
            assert go % 24 >= C["shift"][0] - 1e-9 and (end - 1e-9) % 24 <= C["shift"][1]


def test_checking_the_wall_beats_the_clock():
    assert R["ready"]["days"] < R["clock"]["days"] - 1 and R["ready"]["spoiled"] == 0


def test_a_dehumidifier_does_as_much_as_a_robot_twice_as_fast():
    assert R["dryer"]["end"] < R["fast"]["end"] + 3


def test_on_a_big_floor_the_robot_is_the_slow_part():
    big = {**C, "rooms": 20}
    a = {r: average(big, r, range(1, 41))["end"] for r in RULES}
    assert a["fast"] < 0.75 * a["dryer"]


def test_the_dehumidifier_never_makes_a_room_slower():
    for q in floor(C, 9, 60):
        assert dry_hours(C, q, True) <= dry_hours(C, q) + 1e-9


def test_web_page_gives_the_same_floors():
    js = """import{run,floor,RULES}from'./web/model.js';const c=JSON.parse(process.argv[1]);
    console.log(JSON.stringify([3,18,77].map(s=>{const q=floor(c,s);return{q,r:[...RULES.map(r=>run(c,q,r)),run(c,q,'own',[5,3,1,0,2,4],2)].map(x=>[x.end,x.wait,x.spoiled,x.work,x.log.length])}})))"""
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(C)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for s, g in zip((3, 18, 77), got):
        q = floor(C, s)
        assert g["q"] == q
        for x, row in zip([run(C, q, r) for r in RULES] + [run(C, q, "own", [5, 3, 1, 0, 2, 4], 2)], g["r"]):
            assert row == pytest.approx([x["end"], x["wait"], x["spoiled"], x["work"], len(x["log"])])


def test_best_plan_is_not_slower_than_the_rule():
    q = floor(C, 7)
    assert best(C, q)[0] <= run(C, q, "dryer")["end"] + 1e-9
