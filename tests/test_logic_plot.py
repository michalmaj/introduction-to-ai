from introai.logic.hall import HALLS_DIR, FloodedHall
from introai.logic.plot import plot_hall
from introai.logic.reference import describe_cell, dpll_entails, explore


def test_plot_hall_without_and_with_an_exploration():
    hall = FloodedHall.from_file(HALLS_DIR / "flooded_4x4.txt")
    ax = plot_hall(hall, title="the hall")
    assert ax.get_title() == "the hall"
    assert not any(t.get_text() == "W" for t in ax.texts)  # water is hidden
    run = explore(hall, describe_cell, dpll_entails)
    ax = plot_hall(hall, run)
    labels = [t.get_text() for t in ax.texts]
    assert labels.count("W") == len(run.water_found)
    assert labels.count("?") == len(run.unknown)
    ax = plot_hall(hall, run, show_water=True)
    assert [t.get_text() for t in ax.texts].count("W") == len(hall.water)
