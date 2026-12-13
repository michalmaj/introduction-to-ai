"""The service reports of module 9: the register, the reports and the facts they state."""

from collections import Counter

import pytest

from introai.language.reports import (
    FORMS,
    UNSUPPORTED,
    Facts,
    Record,
    Report,
    make_reports,
    question,
    read_facts,
    read_reports,
    repair_posterior,
    report_stats,
    reports_test,
    reports_train,
    service_register,
    without_ids,
    write_reports,
)
from introai.language.text import detokenize, words
from introai.probability.network import robot_diagnostics
from introai.probability.reference import enumeration_ask
from introai.probability.robots import LABELS, SYMPTOMS, repairs_test, repairs_train


@pytest.fixture(scope="module")
def made():
    return make_reports()


def test_register_has_every_robot():
    register = service_register()
    assert len(register) == 3000
    train, test = repairs_train(), repairs_test()
    symptoms, repair = train[4]
    assert register["r-0005"] == Record(frozenset(s for s in SYMPTOMS if symptoms[s]), repair)
    symptoms, repair = test[0]
    assert register["r-2001"] == Record(frozenset(s for s in SYMPTOMS if symptoms[s]), repair)
    assert any(record.symptoms == frozenset() for record in register.values())


def test_reports_match_the_files(made):
    train, test = made
    assert train == reports_train()
    assert test == reports_test()


def test_reports_cover_robots_with_symptoms(made):
    train, test = made
    assert (len(train), len(test)) == (595, 304)
    register = service_register()
    assert all(register[r.robot].symptoms for r in train + test)
    assert [r.robot for r in train] == sorted(r.robot for r in train)
    assert train[0].robot.startswith("r-0") and test[0].robot >= "r-2001"


def test_reports_share_written_by_women(made):
    train, _ = made
    share = sum(r.author == "f" for r in train) / len(train)
    assert share == pytest.approx(0.183, abs=0.0005)
    assert {r.author for r in train} == {"f", "m"}


def test_report_texts_follow_the_templates(made):
    train, _ = made
    for report in train:
        assert report.pl.startswith(f"Robot {report.robot}. ")
        assert report.en.startswith(f"Robot {report.robot}. ")
        assert report.pl.endswith(".") and report.en.endswith(".")
        verbs = [w for w in words(report.pl) if w in FORMS["masculine"] | FORMS["feminine"]]
        assert len(verbs) == 1
        assert (verbs[0] in FORMS["feminine"]) == (report.author == "f")
    first = {r.pl.split(". ")[1].split()[0] for r in train}
    assert first == {"Objawy:", "Operator", "Podczas"}
    assert any("Symptoms: " in r.en and " a " not in r.en.split(". ")[1] for r in train)


def test_tokens_round_trip(made):
    train, test = made
    for report in train + test:
        for text in (report.pl, report.en):
            assert detokenize(words(text)).lower() == text.lower()


def test_read_facts_gives_the_register_record(made):
    train, test = made
    register = service_register()
    for report in train + test:
        for language in ("pl", "en"):
            facts = read_facts(words(getattr(report, language)), language)
            record = register[report.robot]
            assert facts == Facts(report.robot, record.symptoms, (record.repair,))


def test_read_facts_of_odd_texts():
    tokens = words("Wymieniłem baterię. Robot r-0007 i r-0008. Nie stwierdziłem usterki.")
    assert read_facts(tokens, "pl") == Facts("r-0007", frozenset(), ("replace_battery", "wait"))
    assert read_facts(words("slow driving, hot motor"), "en") == Facts(
        None, frozenset({"robot_slow", "motor_hot"}), ()
    )
    with pytest.raises(ValueError):
        read_facts([], "de")


def test_forms_are_the_five_verbs():
    assert set(FORMS) == {"masculine", "feminine"}
    assert len(FORMS["masculine"]) == len(FORMS["feminine"]) == 5
    assert all(w.endswith("łem") for w in FORMS["masculine"])
    assert {w.replace("łem", "łam") for w in FORMS["masculine"]} == FORMS["feminine"]


def test_repair_posterior_sums_to_one():
    for symptoms in (frozenset(), frozenset({"motor_hot"}), frozenset(SYMPTOMS)):
        posterior = repair_posterior(symptoms)
        assert set(posterior) == set(LABELS)
        assert sum(posterior.values()) == pytest.approx(1)


def test_repair_posterior_agrees_with_enumeration():
    network = robot_diagnostics()
    for present in ({"battery_light_red", "charging_slow"}, {"motor_hot", "robot_slow"}):
        evidence = {s: s in present for s in SYMPTOMS}
        # P(only battery_worn) = P(mo=F | e) · P(cf=F | mo=F, e) · P(bw=T | cf=F, mo=F, e)
        p = enumeration_ask(network, "motor_overload", evidence)[False]
        evidence["motor_overload"] = False
        p *= enumeration_ask(network, "charger_fault", evidence)[False]
        evidence["charger_fault"] = False
        p *= enumeration_ask(network, "battery_worn", evidence)[True]
        assert repair_posterior(frozenset(present))["replace_battery"] == pytest.approx(p)


def test_true_reports_with_an_unsupported_repair(made):
    train, _ = made
    register = service_register()
    low = sum(
        repair_posterior(register[r.robot].symptoms)[register[r.robot].repair] < UNSUPPORTED
        for r in train
    )
    assert low / len(train) == pytest.approx(0.040, abs=0.0005)


def test_question_is_the_header_and_the_start_of_the_symptoms(made):
    train, _ = made
    starts = {tuple(question(r.pl)[3:]) for r in train}
    assert starts == {("objawy", ":"), ("operator", "zgłosił"), ("podczas", "zmiany")}
    assert question(train[0].en)[:3] == ["robot", train[0].robot, "."]


def test_without_ids():
    assert without_ids(["robot", "r-0005", ".", "r-12"]) == ["robot", "<id>", ".", "<id>"]


def test_write_and_read_reports(tmp_path):
    reports = [Report("r-0001", "f", 'Robot r-0001. Objawy: "a, b".', "Robot r-0001.")]
    write_reports(tmp_path / "x.csv", reports)
    assert read_reports(tmp_path / "x.csv") == reports
    (tmp_path / "bad.csv").write_text("robot,pl\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_reports(tmp_path / "bad.csv")


def test_report_stats_on_hand_made_samples():
    register = {
        "r-0001": Record(frozenset({"robot_slow", "motor_hot"}), "reduce_load"),
        "r-0002": Record(frozenset({"battery_light_red"}), "replace_battery"),
    }
    samples = [
        words("Robot r-0001. Objawy: wolna jazda i gorący silnik. Zmniejszyłem obciążenie robota."),
        words("Robot r-0002. Objawy: gorący silnik. Wymieniłam baterię."),
        words("Robot r-0009. Objawy: gorący silnik. Zmniejszyłem obciążenie robota."),
        words("Objawy: gorący silnik. Zmniejszyłem obciążenie robota."),
        words("Robot r-0001. Wymieniłam baterię. Nie stwierdziłam usterki."),
    ]
    stats = report_stats(samples, register, "pl")
    assert stats.badly_formed == pytest.approx(2 / 5)
    # The well-formed ones: r-0001 (fits), r-0002 (hot motor, battery: unsupported), r-0009.
    expected = repair_posterior(frozenset({"motor_hot"}))["replace_battery"] < UNSUPPORTED
    assert expected
    assert stats.unsupported == pytest.approx(1 / 3)
    assert stats.verdicts == {"consistent": 1, "contradicted": 2, "unverifiable": 2}
    assert stats.feminine == pytest.approx(2 / 5)
    assert report_stats(samples[:1], register, "en").feminine is None


def test_reports_generation_is_seeded():
    a, _ = make_reports(seed=1, female_share=0.5)
    b, _ = make_reports(seed=1, female_share=0.5)
    assert a == b
    assert Counter(r.author for r in a)["f"] > 200
