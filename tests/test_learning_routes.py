import random

import pytest

from introai.learning.routes import (
    FEATURES,
    ROUTES_DIR,
    UNITS,
    energy,
    read_routes,
    routes_test,
    routes_train,
    sample_routes,
    with_product,
    write_routes,
)


def test_energy_formula():
    assert energy(0, 0) == pytest.approx(6.0)
    assert energy(100, 0) == pytest.approx(6 + 3.0)
    assert energy(0, 10) == pytest.approx(6 + 1.0)
    assert energy(100, 10) == pytest.approx(6 + 3.0 + 1.0 + 6.0)


def test_features_and_units():
    assert FEATURES == ("length", "load")
    assert UNITS == {"length": "m", "load": "kg", "energy": "Wh"}


def test_sample_routes_and_the_files(tmp_path):
    for name, n, seed, rows in (
        ("routes_train.csv", 300, 91, routes_train()),
        ("routes_test.csv", 200, 92, routes_test()),
    ):
        drawn = sample_routes(n, random.Random(seed))
        assert drawn == rows
        path = tmp_path / name
        write_routes(path, drawn)
        assert path.read_text(encoding="utf-8") == (ROUTES_DIR / name).read_text(encoding="utf-8")
        assert read_routes(path) == drawn


def test_routes_are_in_range():
    rows = routes_train() + routes_test()
    for (length, load), e in rows:
        assert 20 <= length <= 200 and length == int(length)
        assert 0 <= load <= 30 and load * 2 == int(load * 2)
        assert isinstance(e, float) and e == round(e, 1)
        assert e > 0
    lengths = [f[0] for f, _ in rows]
    loads = [f[1] for f, _ in rows]
    assert min(lengths) < 30 and max(lengths) > 190
    assert min(loads) < 2 and max(loads) > 28


def test_noise_is_about_two_and_a_half_wh():
    rows = routes_train()
    residuals = [e - energy(*f) for f, e in rows]
    mean = sum(residuals) / len(residuals)
    spread = (sum((r - mean) ** 2 for r in residuals) / len(residuals)) ** 0.5
    assert abs(mean) < 0.5
    assert 2.0 < spread < 3.0


def test_read_routes_errors(tmp_path):
    path = tmp_path / "bad.csv"
    for text, message in (
        ("", "line 1"),
        ("length,load\n", "line 1"),
        ("length,load,energy\n100,10\n", "line 2"),
        ("length,load,energy\n100,10,12.0\nx,1,2\n", "line 3"),
    ):
        path.write_text(text, encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            read_routes(path)


def test_with_product():
    rows = [((100.0, 10.0), 12.0), ((20.0, 0.5), 3.1)]
    assert with_product(rows) == [((100.0, 10.0, 1000.0), 12.0), ((20.0, 0.5, 10.0), 3.1)]
    assert rows == [((100.0, 10.0), 12.0), ((20.0, 0.5), 3.1)]
