"""Talk to your expert system about a broken warehouse robot.

Run it from the repository root:

    uv run python modules/05_knowledge_and_logic/03_backward_chaining/consult.py

Answer each question with yes or no; answer why to see what the system is trying to
establish. Add --reference to talk to the course's version instead of yours, and
--rules FILE to use your own rule file instead of data/rules/robot_diagnostics.txt
(the goals are then the conclusions that no rule uses, in file order).
"""

import argparse
import sys
from pathlib import Path

from introai.logic.consult import consult
from introai.logic.rules import DIAGNOSES, final_conclusions, read_rules, robot_diagnostics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Diagnose a warehouse robot with rules.")
    parser.add_argument("--reference", action="store_true", help="use the course's version")
    parser.add_argument("--rules", metavar="FILE", help="a rule file instead of the robot's")
    args = parser.parse_args(argv)
    rules, goals = robot_diagnostics(), DIAGNOSES
    if args.rules:
        try:
            rules = read_rules(args.rules)
        except (OSError, ValueError) as error:
            print(f"Cannot use the rules in {args.rules}: {error}")
            return 2
        goals = final_conclusions(rules)
    if args.reference:
        from introai.logic import reference as algorithms
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import task as algorithms
    print("Think of a robot with a problem and answer the questions (yes / no / why).")
    try:
        consult(rules, goals, algorithms.backward_chain, algorithms.explain)
    except NotImplementedError as error:
        print(error)
        print("Run it with --reference to talk to the course's version meanwhile.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
