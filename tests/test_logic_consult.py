from introai.logic.consult import consult
from introai.logic.reference import backward_chain, explain
from introai.logic.rules import DIAGNOSES, parse_rule, robot_diagnostics


class Script:
    """Plays the user: answers from a dict, or scripted replies first."""

    def __init__(self, truth=(), replies=()):
        self.truth = set(truth)
        self.replies = list(replies)
        self.prompts = []
        self.written = []

    def read(self, prompt):
        self.prompts.append(prompt)
        if self.replies:
            reply = self.replies.pop(0)
            if reply is EOFError:
                raise EOFError
            return reply
        observation = prompt.removeprefix("Is it true that ").split("?")[0]
        return "yes" if observation in self.truth else "no"

    def write(self, text=""):
        self.written.append(text)


def run(script, rules=None, goals=None):
    return consult(
        rules or robot_diagnostics(), goals or DIAGNOSES, backward_chain, explain,
        read=script.read, write=script.write,
    )  # fmt: skip


def test_a_full_consultation():
    user = Script({"battery_light_red", "charging_slow", "charger_led_off"})
    assert run(user) == "repair_charger"
    assert user.prompts[0] == "Is it true that battery_light_red? [yes/no/why] "
    assert "Diagnosis: repair_charger" in user.written
    lines = user.written[user.written.index("How I know:") + 1 :]
    assert lines == [
        "  repair_charger: from charger_fault",
        "    charger_fault: from power_fault and charger_led_off",
        "      power_fault: from battery_light_red and charging_slow",
        "        battery_light_red: observed",
        "        charging_slow: observed",
        "      charger_led_off: observed",
    ]


def test_why_explains_the_chain_of_goals():
    user = Script({"battery_light_red"}, replies=["why", "yes", "WHY", "n"])
    run(user)
    assert user.written[0] == (
        "I am trying to establish power_fault, which is needed for battery_worn, "
        "which is needed for replace_battery."
    )
    assert user.prompts[0] == user.prompts[1]  # asked again after "why"
    assert user.written[1] == user.written[0]  # charging_slow is asked for the same goals


def test_why_for_a_goal_asked_directly():
    rules = [parse_rule("a => b")]
    user = Script(replies=["why", "y"])
    assert run(user, rules, ["a"]) == "a"
    assert user.written[0] == "You asked about a directly."


def test_answers_are_not_asked_again_across_goals():
    user = Script()
    assert run(user) is None
    asked = [p.removeprefix("Is it true that ").split("?")[0] for p in user.prompts]
    assert len(asked) == len(set(asked))
    assert user.written[-1] == "No diagnosis found."


def test_invalid_answers_are_repeated_with_a_hint():
    user = Script(replies=["maybe", "", "y", "y", "n"])
    run(user)
    assert user.written[:2] == ["Please answer yes, no or why.", "Please answer yes, no or why."]
    assert user.prompts[0] == user.prompts[1] == user.prompts[2]


def test_end_of_input_stops_the_consultation():
    user = Script(replies=["y", EOFError])
    assert run(user) is None
    assert user.written[-1] == "Consultation interrupted."
