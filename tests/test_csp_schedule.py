"""The warehouse delivery day: loading, the five rules, the reference model and the plots."""

import itertools
import math

import matplotlib
import pytest

from introai.csp import reference as ref
from introai.csp.schedule import DAYS_DIR, Delivery, DeliveryDay, Ramp
from introai.trace import TraceLimitExceeded, record

matplotlib.use("Agg")

# Valid schedules of the `small` day, each with one property a wrong model may reject.
SMALL_SCHEDULES = {
    "touching_on_a_ramp": {
        "D1": ("R1", 7), "D2": ("R1", 9), "D3": ("R1", 12), "D4": ("R2", 7),
        "D5": ("R2", 10), "D6": ("R2", 13), "D7": ("R3", 6), "D8": ("R3", 8),
    },
    "forklift_back_to_back": {
        "D1": ("R1", 6), "D2": ("R1", 8), "D3": ("R1", 12), "D4": ("R3", 6),
        "D5": ("R3", 9), "D6": ("R3", 11), "D7": ("R2", 12), "D8": ("R2", 8),
    },
    "order_touching": {
        "D1": ("R1", 6), "D2": ("R1", 9), "D3": ("R1", 12), "D4": ("R2", 10),
        "D5": ("R2", 8), "D6": ("R3", 13), "D7": ("R3", 11), "D8": ("R3", 6),
    },
}  # fmt: skip
MINI_CANDIDATES = [
    ({"A": ("R1", 8), "B": ("R1", 9), "C": ("R2", 10)}, "ramp"),
    ({"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 10)}, "none"),
    ({"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 11)}, "hours"),
    ({"A": ("R1", 9), "B": ("R2", 8), "C": ("R2", 10)}, "order"),
    ({"A": ("R2", 8), "B": ("R1", 9), "C": ("R1", 10)}, "cold"),
    ({"A": ("R1", 8), "B": ("R1", 10), "C": ("R2", 10)}, "forklift"),
]


def day(name):
    return DeliveryDay.from_file(DAYS_DIR / f"{name}.toml")


def write(tmp_path, text):
    path = tmp_path / "day.toml"
    path.write_text(text, encoding="utf-8")
    return path


GOOD = """
opens = 8
closes = 12
precedence = [["A", "B"]]

[[ramps]]
name = "R1"
refrigerated = true

[[deliveries]]
name = "A"
duration = 2
refrigerated = true

[[deliveries]]
name = "B"
duration = 1
forklift = "W"
"""


def test_loading_a_day(tmp_path):
    loaded = DeliveryDay.from_file(write(tmp_path, GOOD))
    assert (loaded.opens, loaded.closes) == (8, 12)
    assert loaded.ramps == (Ramp("R1", True),)
    assert loaded.deliveries == (Delivery("A", 2, True), Delivery("B", 1, False, "W"))
    assert loaded.precedence == (("A", "B"),)
    assert loaded.delivery("B").forklift == "W" and loaded.ramp("R1").refrigerated


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda t: t.replace('[["A", "B"]]', '[["A", "Q"]]'), "Q"),
        (lambda t: t.replace("duration = 2", "duration = 5"), "longer than the day"),
        (lambda t: t.replace("duration = 2", "duration = 0"), "at least 1"),
        (lambda t: t.replace('[[ramps]]\nname = "R1"\nrefrigerated = true\n', ""), "ramp"),
        (lambda t: t.replace("closes = 12", "closes = 8"), "closes"),
        (lambda t: t.replace('name = "B"', 'name = "A"'), "twice"),
        (lambda t: t.replace("forklift", "forklfit"), "forklfit"),
    ],
    ids=["unknown_name", "too_long", "zero_duration", "no_ramps", "empty_day", "duplicate",
         "unknown_key"],
)  # fmt: skip
def test_loading_rejects_bad_days(tmp_path, change, message):
    with pytest.raises(ValueError, match=message):
        DeliveryDay.from_file(write(tmp_path, change(GOOD)))


def test_the_four_days():
    mini, small, over, peak = (day(n) for n in ("mini", "small", "overbooked", "peak"))
    assert (mini.opens, mini.closes, [r.name for r in mini.ramps]) == (8, 12, ["R1", "R2"])
    assert [(d.name, d.duration, d.refrigerated, d.forklift) for d in mini.deliveries] == [
        ("A", 2, True, None),
        ("B", 1, False, "W"),
        ("C", 2, False, "W"),
    ]
    assert mini.precedence == (("A", "C"),)
    assert (small.opens, small.closes, len(small.ramps), len(small.deliveries)) == (6, 14, 3, 8)
    assert small.precedence == (("D4", "D6"), ("D1", "D5"))
    assert over.deliveries == (*small.deliveries, Delivery("D9", 2, True))
    assert sum(d.duration for d in over.deliveries if d.refrigerated) == 9
    assert (peak.opens, peak.closes, len(peak.ramps), len(peak.deliveries)) == (6, 15, 4, 16)
    assert sum(d.duration for d in peak.deliveries) == len(peak.ramps) * 9  # 36 ramp-hours
    assert peak.precedence == (("D1", "D10"), ("D11", "D2"), ("D10", "D6"))
    assert [d.name for d in peak.deliveries if d.refrigerated] == ["D7", "D10", "D12", "D13"]
    assert {d.name: d.forklift for d in peak.deliveries if d.forklift} == {
        "D6": "W2", "D7": "W2", "D9": "W2", "D14": "W1", "D16": "W1",
    }  # fmt: skip


@pytest.mark.parametrize("candidate, rule", MINI_CANDIDATES)
def test_part_a_candidates_break_exactly_the_pinned_rule(candidate, rule):
    found = [r for r, _ in ref.schedule_violations(day("mini"), candidate)]
    assert found == ([] if rule == "none" else [rule])


def test_violations_name_the_deliveries():
    mini = day("mini")
    assert ref.schedule_violations(mini, MINI_CANDIDATES[0][0]) == [("ramp", ("A", "B"))]
    assert ref.schedule_violations(mini, {"A": ("R1", 8), "B": ("R2", 9)}) == [("missing", ("C",))]
    assert ref.schedule_violations(mini, {**MINI_CANDIDATES[1][0], "B": ("R7", 9)}) == [
        ("unknown ramp", ("B",))
    ]


@pytest.mark.parametrize("key", list(SMALL_SCHEDULES))
def test_pinned_small_schedules_are_valid(key):
    schedule = SMALL_SCHEDULES[key]
    assert ref.schedule_violations(day("small"), schedule) == []
    assert ref.delivery_csp(day("small")).is_solution(schedule)


def test_reference_model_of_small():
    csp = ref.delivery_csp(day("small"))
    assert csp.variables == tuple(f"D{i}" for i in range(1, 9))
    assert [len(csp.domains[v]) for v in csp.variables] == [7, 6, 7, 18, 21, 24, 21, 15]
    assert len(csp.constraints) == 33
    assert math.prod(len(d) for d in csp.domains.values()) == 840_157_920
    assert csp.domains["D1"] == tuple(("R1", h) for h in range(6, 13))
    assert csp.domains["D4"][:2] == (("R1", 6), ("R1", 7)) and csp.domains["D4"][-1] == ("R3", 11)
    names = sorted({c.name for c in csp.constraints})
    assert names == ["forklift", "order", "ramp"]
    assert len(csp.neighbours("D1")) == 7  # the ramp rule makes the graph complete


def test_mini_has_four_solutions():
    csp = ref.delivery_csp(day("mini"))
    assert [len(csp.domains[v]) for v in csp.variables] == [3, 8, 6]
    solutions = [
        dict(zip(csp.variables, values))
        for values in itertools.product(*csp.domains.values())
        if csp.is_solution(dict(zip(csp.variables, values)))
    ]
    assert solutions == [
        {"A": ("R1", 8), "B": ("R2", 8), "C": ("R1", 10)},
        {"A": ("R1", 8), "B": ("R2", 8), "C": ("R2", 10)},
        {"A": ("R1", 8), "B": ("R2", 9), "C": ("R1", 10)},
        {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 10)},
    ]
    assert all(ref.schedule_violations(day("mini"), s) == [] for s in solutions)


CONFIGS = {
    "plain": {},
    "MRV": {"select": ref.mrv},
    "FC": {"inference": ref.forward_check},
    "MRV+FC": {"select": ref.mrv, "inference": ref.forward_check},
    "MRV+FC+LCV": {"select": ref.mrv, "inference": ref.forward_check, "order": ref.lcv},
    "MRV+MAC": {"select": ref.mrv, "inference": ref.mac},
}
OVER = "over"
MEASURED = {
    "small": [(8, 149), (8, 158), (8, 396), (8, 398), (8, 2_155), (8, 1_742)],
    "overbooked": [
        (30_219, 1_291_828), (50, 582), (36, 2_836), (42, 3_109), (42, 6_647), (12, 7_607),
    ],
    "peak": [OVER, OVER, OVER, (16, 2_397), (2_076, 119_112), (16, 26_560)],
}  # fmt: skip


@pytest.mark.parametrize(
    "name, config",
    [(name, config) for name in MEASURED for config in CONFIGS],
    ids=[f"{name}-{config}" for name in MEASURED for config in CONFIGS],
)
def test_measured_table(name, config):
    expected = MEASURED[name][list(CONFIGS).index(config)]
    csp = ref.delivery_csp(day(name))
    if expected == OVER:
        with pytest.raises(TraceLimitExceeded), record(300_000, {"check"}, keep=False):
            ref.backtracking_search(csp, **CONFIGS[config])
        return
    with record(kinds={"assign", "check"}, keep=False) as trace:
        found = ref.backtracking_search(csp, **CONFIGS[config])
    assert (trace.count("assign"), trace.count("check")) == expected
    if name == "overbooked":
        assert found is None
    else:
        assert ref.schedule_violations(day(name), found) == []


def test_ac3_alone_on_the_days():
    for name, removed in [("small", 22), ("overbooked", 22), ("peak", 56)]:
        csp = ref.delivery_csp(day(name))
        result = ref.ac3(csp)
        assert result is not None
        assert sum(len(csp.domains[v]) - len(result[v]) for v in csp.variables) == removed


def test_plot_schedule_draws_one_bar_per_delivery():
    from introai.csp.plot import plot_schedule

    schedule = SMALL_SCHEDULES["touching_on_a_ramp"]
    ax = plot_schedule(day("small"), schedule)
    assert len(ax.patches) >= 8
    labels = [t.get_text() for t in ax.texts]
    assert any(label.startswith("D5") and "W1" in label for label in labels)
    assert [t.get_text() for t in ax.get_yticklabels()] == ["R1 (cold)", "R2", "R3"]
    legend = [t.get_text() for t in ax.get_legend().get_texts()]
    assert legend == ["refrigerated", "other"]


def test_plot_map_labels_every_voivodeship_with_its_colour():
    from introai.csp.examples import VOIVODESHIPS
    from introai.csp.plot import plot_map

    ax = plot_map({"WP": "red", "LD": "green"}, highlight=[("WP", "LD")])
    labels = {t.get_text() for t in ax.texts}
    assert "WP\nR" in labels and "LD\nG" in labels and "MZ" in labels
    assert len([t for t in ax.texts]) == len(VOIVODESHIPS)


# --- arrival hours (lesson 4.5) ----------------------------------------------------------


def test_deliveries_without_arrival_arrive_at_opening():
    small = day("small")
    assert all(d.arrives is None for d in small.deliveries)
    assert all(small.arrival(d) == small.opens for d in small.deliveries)


def test_loading_reads_arrival_hours(tmp_path):
    text = GOOD.replace('name = "B"\nduration = 1', 'name = "B"\nduration = 1\narrives = 10')
    loaded = DeliveryDay.from_file(write(tmp_path, text))
    assert loaded.delivery("B").arrives == 10
    assert loaded.arrival(loaded.delivery("B")) == 10
    assert loaded.arrival(loaded.delivery("A")) == 8


@pytest.mark.parametrize("arrives, words", [(7, "before the day opens"), (12, "too late")])
def test_arrival_hours_are_validated(tmp_path, arrives, words):
    text = GOOD.replace(
        'name = "B"\nduration = 1', f'name = "B"\nduration = 1\narrives = {arrives}'
    )
    with pytest.raises(ValueError, match=words):
        DeliveryDay.from_file(write(tmp_path, text))


def test_the_rush_day():
    rush = day("rush")
    assert (rush.opens, rush.closes, [r.name for r in rush.ramps]) == (6, 16, ["R1", "R2", "R3"])
    assert [r.refrigerated for r in rush.ramps] == [True, False, False]
    rows = [(d.name, d.duration, d.refrigerated, d.forklift, d.arrives) for d in rush.deliveries]
    assert rows == [
        ("D1", 2, True, None, 8), ("D2", 1, True, None, 10), ("D3", 3, True, None, 7),
        ("D4", 1, False, None, 6), ("D5", 1, False, "W1", 10), ("D6", 2, False, None, 6),
        ("D7", 2, False, "W1", 12), ("D8", 2, False, None, 8), ("D9", 2, False, "W1", 6),
        ("D10", 2, False, None, 7), ("D11", 1, False, None, 8), ("D12", 2, False, None, 7),
    ]  # fmt: skip
    assert rush.precedence == (("D4", "D8"), ("D2", "D10"))


def test_model_domains_start_at_arrival():
    rush = day("rush")
    csp = ref.delivery_csp(rush)
    assert min(start for _, start in csp.domains["D7"]) == 12
    assert {ramp for ramp, _ in csp.domains["D1"]} == {"R1"}
    small = day("small")
    assert min(start for _, start in ref.delivery_csp(small).domains["D1"]) == small.opens


def test_violations_report_an_early_start():
    rush = day("rush")
    schedule = ref.backtracking_search(ref.delivery_csp(rush), ref.mrv, inference=ref.forward_check)
    assert ref.schedule_violations(rush, schedule) == []
    early = dict(schedule, D7=(schedule["D7"][0], 10))
    assert ("arrival", ("D7",)) in ref.schedule_violations(rush, early)
