"""Self-check for lesson 7.3: the perceptron and a small neural network.

Run from the repository root:

    uv run pytest modules/07_machine_learning/03_perceptron

Part A gates and the XOR network are checked by what they compute on the four inputs,
so any correct weights pass; the perceptron trace is compared with the course's numbers
within ±0.002 (epochs exactly). Part B is compared with the course's reference on
hand-made cases and on a network trained on robots of the service log, and checked for
properties every correct implementation has: a sum of exactly 0 gives 0, the bias is
learned too, corrections come after each example, each layer takes the previous layer's
outputs, wrong sizes are refused, and inputs are not changed.
"""

import copy

import pytest

from introai.learning.examples import band_worked, perceptron_exercise, perceptron_worked
from introai.learning.network import one_hot, sigmoid, step, train_network
from introai.learning.reference import epochs_used, perceptron_steps
from introai.learning.reference import forward as course_forward
from introai.learning.reference import perceptron_output as course_output
from introai.learning.reference import train_perceptron as course_train
from introai.learning.robots import LABELS, measurements_train
from introai.testing.ast_checks import find_reference_imports
from introai.testing.budget import StepBudgetExceeded, step_budget

STEP_BUDGET = 200_000  # lines executed in task.py during one call
TOLERANCE = 1e-9
INPUTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
GATES = {
    "AND_WEIGHTS": lambda a, b: a & b,
    "OR_WEIGHTS": lambda a, b: a | b,
    "NAND_WEIGHTS": lambda a, b: 1 - (a & b),
}


def run(impl, name, *args):
    """Call impl.<name>(*args). Crashes and endless loops become hints."""
    failure = None
    try:
        with step_budget(impl.__file__, STEP_BUDGET):
            return getattr(impl, name)(*args)
    except NotImplementedError as error:
        failure = str(error) if "TODO" in str(error) else f"{name} is not written yet"
    except (IndexError, TypeError) as error:
        failure = (
            f"{name} raised {type(error).__name__} ({error}). Weights and inputs are lists or "
            "tuples of numbers; a network is a list of layers, a layer a list of neurons, a "
            "neuron a pair (weights, bias)."
        )
    except ValueError as error:
        failure = f"{name} raised ValueError ({error}) on an ordinary case."
        if name == "forward":
            failure += (
                " The sizes in this network do match: does each layer take the outputs of the "
                "previous layer as its inputs, and not the inputs of the network?"
            )
    except (OverflowError, ZeroDivisionError) as error:
        failure = f"{name} raised {type(error).__name__} ({error}) on an ordinary case."
    except RecursionError:
        failure = f"{name} recursed too deeply. Check the case that ends the recursion."
    except StepBudgetExceeded:
        failure = (
            f"{name} ran for too long (over {STEP_BUDGET:,} lines of task.py in one call). Does "
            "training stop after epochs epochs?"
        )
    pytest.fail(failure, pytrace=False)


def vector(got, call, width=None):
    if got is None:
        pytest.fail(f"{call} returned None. Did you forget to return the result?", pytrace=False)
    if not isinstance(got, list | tuple) or any(
        isinstance(v, bool) or not isinstance(v, int | float) for v in got
    ):
        pytest.fail(f"{call} returned {got!r}: expected a list of numbers", pytrace=False)
    if width is not None and len(got) != width:
        pytest.fail(f"{call} returned {len(got)} numbers, expected {width}", pytrace=False)
    return list(got)


def close(a, b):
    return len(a) == len(b) and all(abs(x - y) <= TOLERANCE for x, y in zip(a, b))


# --- Part A -----------------------------------------------------------------------------


def gate_answer(impl, name):
    value = getattr(impl, name)
    if value is None:
        pytest.fail(f"Part A: fill in {name}", pytrace=False)
    if (
        not isinstance(value, tuple | list)
        or len(value) != 3
        or any(isinstance(v, bool) or not isinstance(v, int | float) for v in value)
    ):
        pytest.fail(f"Part A: {name} is a tuple of three numbers (w1, w2, b)", pytrace=False)
    return value


def network_answer(impl):
    value = impl.XOR_NETWORK
    if value is None:
        pytest.fail("Part A: fill in XOR_NETWORK", pytrace=False)
    try:
        return [course_forward(value, x, step) for x in INPUTS]
    except (TypeError, ValueError, IndexError):
        failure = (
            "Part A: XOR_NETWORK is a list of layers; a layer is a list of neurons; a neuron is "
            "a pair (weights, bias) with one weight per input of its layer, e.g. "
            "[[((1, 1, 1), -2)], [((1,), 0)]] for three inputs and one hidden neuron"
        )
    pytest.fail(failure, pytrace=False)


def test_part_a(impl):
    # pytrace=False everywhere in Part A: pytest must not print the answers.
    wrong = {"gates": 0, "network": 0, "trace": 0}
    for name, gate in GATES.items():
        w1, w2, b = gate_answer(impl, name)
        wrong["gates"] += any(course_output((w1, w2), b, x) != gate(*x) for x in INPUTS)
    outputs = network_answer(impl)
    wrong["network"] += any(out != [a ^ b] for out, (a, b) in zip(outputs, INPUTS))
    ex = perceptron_exercise()
    steps = perceptron_steps(list(ex.examples), 20, ex.rate)
    first = [s for s in steps if s.epoch == 1][-1]
    numbers = {
        "AFTER_EPOCH_1": (*first.weights, first.bias),
        "FINAL": (*steps[-1].weights, steps[-1].bias),
    }
    for name, expected in numbers.items():
        value = getattr(impl, name)
        if value is None:
            pytest.fail(f"Part A: fill in {name}", pytrace=False)
        if (
            not isinstance(value, tuple | list)
            or len(value) != 3
            or any(isinstance(v, bool) or not isinstance(v, int | float) for v in value)
        ):
            pytest.fail(f"Part A: {name} is a tuple of three numbers (w1, w2, b)", pytrace=False)
        wrong["trace"] += any(abs(v - e) > 0.002 for v, e in zip(value, expected))
    if impl.EPOCHS is None:
        pytest.fail("Part A: fill in EPOCHS", pytrace=False)
    if isinstance(impl.EPOCHS, bool) or not isinstance(impl.EPOCHS, int):
        pytest.fail("Part A: EPOCHS is a whole number", pytrace=False)
    wrong["trace"] += impl.EPOCHS != epochs_used(steps)
    total = sum(wrong.values())
    if total:
        hints = {
            "gates": "the gates: check each one on all four inputs (the output is 1 only when "
            "the sum is greater than 0)",
            "network": "XOR_NETWORK: check its output on all four inputs",
            "trace": "the trace (AFTER_EPOCH_1, FINAL, EPOCHS): go example by example and "
            "correct only after a mistake",
        }
        where = "; ".join(hints[group] for group, count in wrong.items() if count)
        verb = "is" if total == 1 else "are"
        pytest.fail(f"Part A: {total} of the 7 answers {verb} not right yet. Look at {where}.",
                    pytrace=False)  # fmt: skip


# --- Part B: perceptron_output ------------------------------------------------------------


def check_output(impl, weights, bias, x):
    call = f"perceptron_output({weights!r}, {bias!r}, {x!r})"
    got = run(impl, "perceptron_output", list(weights), bias, tuple(x))
    expected = course_output(weights, bias, x)
    if got in (expected, float(expected)) and not isinstance(got, bool):
        return
    total = sum(w * v for w, v in zip(weights, x)) + bias
    if isinstance(got, bool):
        why = "Return the number 1 or 0, not True or False."
    elif total == 0:
        why = "The sum is exactly 0, and the output is 1 only when the sum is greater than 0."
    elif got == total:
        why = "This is the sum itself: the output is 1 if it is greater than 0, else 0."
    else:
        why = "The output is 1 if w1 · x1 + w2 · x2 + … + b > 0, else 0."
    pytest.fail(f"{call} returned {got!r}, expected {expected}. {why}", pytrace=False)


def test_perceptron_output_examples(impl):
    check_output(impl, (1.0, 1.0), -1.5, (1, 1))
    check_output(impl, (1.0, 1.0), -1.5, (1, 0))
    check_output(impl, (1.0, -1.0), 0.0, (1, 1))  # exactly 0
    check_output(impl, (-1.0,), 0.5, (0,))
    check_output(impl, (0.5, 0.5, 0.5), 0.0, (1, 0, 0))
    check_output(impl, (2.0, -3.0), 1.0, (0.5, 0.5))


# --- Part B: train_perceptron -------------------------------------------------------------


def output_first(impl, user):
    """Point at perceptron_output when it is wrong, instead of blaming train_perceptron."""
    for weights, bias, x in [((1.0, 1.0), -1.5, (1, 1)), ((1.0, -1.0), 0.0, (1, 1))]:
        got = run(impl, "perceptron_output", list(weights), bias, x)
        if isinstance(got, bool) or got != course_output(weights, bias, x):
            pytest.fail(
                f"{user} needs your perceptron_output, and perceptron_output is wrong. Fix it "
                "first (test_perceptron_output_examples).",
                pytrace=False,
            )


def check_training(impl, examples, epochs, rate, what):
    call = f"train_perceptron(…, {epochs}, {rate}) ({what})"
    got = run(impl, "train_perceptron", copy.deepcopy(examples), epochs, rate)
    if not isinstance(got, tuple | list) or len(got) != 2:
        pytest.fail(f"{call} returned {got!r}: return the pair (weights, bias)", pytrace=False)
    weights = vector(got[0], call + " weights", len(examples[0][0]))
    bias = got[1]
    if isinstance(bias, bool) or not isinstance(bias, int | float):
        pytest.fail(f"{call} returned the bias {bias!r}: expected a number", pytrace=False)
    expected_w, expected_b = course_train(examples, epochs, rate)
    if close(weights, expected_w) and abs(bias - expected_b) <= TOLERANCE:
        return
    if close(weights, expected_w):
        why = "The weights are right but the bias is not: add rate · (y − output) to it."
    elif bias == 0 and expected_b != 0:
        why = "The bias never changed: after a mistake add rate · (y − output) to it too."
    else:
        why = (
            "Start from zeros, go through the examples in order and correct right after each "
            "mistake (not once per epoch); stop after an epoch without mistakes."
        )
    pytest.fail(
        f"{call} returned ({weights}, {bias}), expected ({expected_w}, {expected_b}). {why}",
        pytrace=False,
    )


def gate_data(gate):
    return [((a, b), gate(a, b)) for a, b in INPUTS]


def test_train_perceptron_examples(impl):
    output_first(impl, "train_perceptron")
    worked = [(tuple(x), y) for x, y in perceptron_worked().examples]
    for name, gate in GATES.items():  # first: their bias is not 0, so a bias that never
        check_training(impl, gate_data(gate), 20, 1.0, name.split("_")[0])  # changes shows
    check_training(impl, worked, 20, 1.0, "the worked example")
    check_training(impl, worked, 20, 0.5, "the worked example, rate 0.5")
    check_training(impl, [((2, 1), 1), ((1, 3), 0), ((-1, 2), 0)], 20, 0.25, "rate 0.25")
    check_training(impl, worked, 1, 1.0, "the worked example, one epoch")


def test_train_perceptron_stops_after_epochs(impl):
    output_first(impl, "train_perceptron")
    xor = gate_data(lambda a, b: a ^ b)
    for epochs in (1, 2, 10):
        check_training(impl, xor, epochs, 1.0, "XOR, which never converges")


# --- Part B: forward ----------------------------------------------------------------------


def check_forward(impl, network, x, activation, what):
    call = f"forward(…, {x!r}, …) ({what})"
    got = vector(run(impl, "forward", copy.deepcopy(network), tuple(x), activation), call)
    expected = course_forward(network, x, activation)
    if close(got, expected):
        return
    raw = course_forward(network[:-1], x, activation)
    last = [sum(w * v for w, v in zip(ws, raw)) + b for ws, b in network[-1]]
    if close(got, last):
        why = "The last layer has no activation here: apply it to every layer."
    elif len(got) != len(expected):
        why = f"Return the outputs of the last layer: {len(expected)} numbers."
    else:
        why = (
            "Each neuron gives activation(Σ w · input + b), and each layer takes the "
            "outputs of the previous layer as its inputs."
        )
    pytest.fail(f"{call} returned {got}, expected {expected}. {why}", pytrace=False)


def test_forward_examples(impl):
    band = band_worked()
    for t in (40.0, 50.0, 55.0, 60.0, 61.0):
        check_forward(impl, band, (t,), step, "the band network, step")
    chain = [[((1.0, 1.0), 0.0)], [((2.0,), 1.0), ((-1.0,), 0.0)], [((1.0, 1.0), 0.0)]]
    check_forward(impl, chain, (1.0, 2.0), lambda z: z, "three layers, no squashing")
    check_forward(impl, chain, (0.5, -1.5), sigmoid, "three layers, sigmoid")
    wide = [[((0.5, -0.5, 1.0), 0.1), ((1.0, 1.0, 1.0), -1.0)], [((1.0, 2.0), -0.5)]]
    check_forward(impl, wide, (1.0, 0.0, 2.0), sigmoid, "three inputs, sigmoid")


def test_forward_rejects_wrong_sizes(impl):
    cases = [
        ([[((1.0, 1.0, 1.0), 0.0)]], (1.0, 2.0), "a neuron with 3 weights gets 2 inputs"),
        ([[((1.0, 1.0), 0.0)], [((1.0, 1.0), 0.0)]], (1.0, 2.0),
         "the second layer gets 1 input but its neuron has 2 weights"),
        ([[((1.0,), 0.0)]], (1.0, 2.0), "a neuron with 1 weight gets 2 inputs"),
        ([[((1.0, 1.0), 0.0), ((1.0, 1.0), 0.0)], [((1.0,), 0.0)]], (1.0, 2.0),
         "the second layer gets 2 inputs but its neuron has 1 weight"),
    ]  # fmt: skip
    for network, x, why in cases:
        failure = None
        try:
            with step_budget(impl.__file__, STEP_BUDGET):
                got = impl.forward(network, x, step)
            failure = (
                f"forward returned {got!r} although {why}: zip would silently drop the extra "
                "numbers, so check the sizes and raise a ValueError"
            )
        except ValueError:
            continue
        except NotImplementedError as error:
            failure = str(error)
        except (IndexError, TypeError) as error:
            failure = (
                f"forward raised {type(error).__name__} when {why}: check the sizes first and "
                "raise a ValueError"
            )
        except StepBudgetExceeded:
            failure = "forward ran for too long"
        pytest.fail(failure, pytrace=False)


@pytest.fixture(scope="module")
def trained_network():
    rows = measurements_train()[:300]
    lows = [min(f[i] for f, _ in rows) for i in range(4)]
    highs = [max(f[i] for f, _ in rows) for i in range(4)]
    inputs = [tuple((f[i] - lows[i]) / (highs[i] - lows[i]) for i in range(4)) for f, _ in rows]
    run = train_network(inputs, [one_hot(label, LABELS) for _, label in rows], 4, 300, 2.0, 0)
    return run.layers, inputs


def test_forward_runs_a_trained_network(impl, trained_network):
    band = band_worked()
    for t in (45.0, 55.0):
        check_forward(impl, band, (t,), step, "the band network, checked first")
    layers, inputs = trained_network
    for k, x in enumerate(inputs[:20]):
        got = vector(run(impl, "forward", copy.deepcopy(layers), x, sigmoid), "forward", 5)
        expected = course_forward(layers, x, sigmoid)
        if not close(got, expected):
            pytest.fail(
                f"On robot {k} of the log, forward through a 4–4–5 network trained by the "
                f"package returned {[round(v, 4) for v in got]}, expected "
                f"{[round(v, 4) for v in expected]}",
                pytrace=False,
            )
        if max(range(5), key=got.__getitem__) != max(range(5), key=expected.__getitem__):
            pytest.fail(f"On robot {k} your network chooses another label", pytrace=False)


def test_inputs_unchanged(impl):
    examples = [((-2, -1), 0), ((1, -2), 1), ((0, -1), 0), ((1, 0), 1)]
    kept = copy.deepcopy(examples)
    run(impl, "train_perceptron", examples, 5, 1.0)
    weights, x = [1.0, -1.0], [1.0, 1.0]
    run(impl, "perceptron_output", weights, 0.0, x)
    network = band_worked()
    network_kept = copy.deepcopy(network)
    point = [55.0]
    run(impl, "forward", network, point, step)
    if examples != kept:
        pytest.fail("train_perceptron changed the examples it was given", pytrace=False)
    if weights != [1.0, -1.0] or x != [1.0, 1.0]:
        pytest.fail("perceptron_output changed its arguments", pytrace=False)
    if network != network_kept or point != [55.0]:
        pytest.fail("forward changed the network or the input", pytrace=False)


def test_task_does_not_import_the_reference(impl_path):
    found = find_reference_imports(impl_path)
    assert not found, (
        f"task.py imports {found}: write the functions yourself instead of importing the "
        "course's reference version"
    )
