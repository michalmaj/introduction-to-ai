import os
import re

import nbformat
import pytest

from introai.authoring.notebooks import (
    NotebookFailed,
    find_notebooks,
    isolated_environment,
    main,
    run_notebook,
    select_shard,
)


def make_notebook(path, *sources):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_code_cell(source) for source in sources]
    path.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, path)
    return path


def test_find_notebooks_skips_checkpoints(tmp_path):
    a = make_notebook(tmp_path / "modules/02/01/experiments.ipynb", "x = 1")
    b = make_notebook(tmp_path / "modules/02/01/experiments.pl.ipynb", "x = 1")
    make_notebook(tmp_path / "modules/02/01/.ipynb_checkpoints/experiments.ipynb", "x = 1")
    make_notebook(tmp_path / "elsewhere/other.ipynb", "x = 1")
    assert find_notebooks(tmp_path) == [a, b]


def test_isolated_environment_sets_and_restores(tmp_path):
    before = dict(os.environ)
    with isolated_environment(tmp_path):
        assert os.environ["INTROAI_IMPLEMENTATION"] == "reference"
        assert os.environ["MPLBACKEND"] == "Agg"
        for name in (
            "MPLCONFIGDIR",
            "IPYTHONDIR",
            "JUPYTER_CONFIG_DIR",
            "JUPYTER_DATA_DIR",
            "JUPYTER_RUNTIME_DIR",
        ):
            assert os.environ[name].startswith(str(tmp_path))
    assert dict(os.environ) == before


def test_isolated_environment_can_select_mine(tmp_path):
    with isolated_environment(tmp_path, implementation="mine"):
        assert os.environ["INTROAI_IMPLEMENTATION"] == "mine"


def test_run_notebook_uses_isolated_headless_environment(tmp_path):
    path = make_notebook(
        tmp_path / "check.ipynb",
        'import os\nassert os.environ["INTROAI_IMPLEMENTATION"] == "reference"',
        'import matplotlib\nassert matplotlib.get_backend().lower() == "agg"',
        'import pathlib\nassert pathlib.Path.cwd().name == "' + tmp_path.name + '"',
    )
    original = path.read_bytes()
    run_notebook(path)
    assert path.read_bytes() == original


def test_run_notebook_reports_failing_cell(tmp_path):
    path = make_notebook(tmp_path / "bad.ipynb", "x = 1", "1 / 0")
    with pytest.raises(NotebookFailed) as info:
        run_notebook(path)
    assert info.value.cell_index == 1
    assert info.value.path == path


def test_main_runs_given_notebooks(tmp_path, capsys):
    good = make_notebook(tmp_path / "good.ipynb", "x = 1")
    bad = make_notebook(tmp_path / "bad.ipynb", "raise ValueError('boom')")
    assert main([str(good)]) == 0
    assert main([str(good), str(bad)]) == 1
    assert "bad.ipynb" in capsys.readouterr().out


def test_shards_cover_every_notebook_once():
    notebooks = [f"nb{i}.ipynb" for i in range(11)]
    for total in (1, 2, 3, 4, 11, 12):
        shards = [select_shard(notebooks, index, total) for index in range(1, total + 1)]
        assert sorted(nb for shard in shards for nb in shard) == sorted(notebooks)
        assert sum(len(shard) for shard in shards) == len(notebooks)
        assert max(map(len, shards)) - min(map(len, shards)) <= 1
        for shard in shards:
            assert shard == [nb for nb in notebooks if nb in shard]


def test_neighbouring_notebooks_go_to_different_shards():
    notebooks = [f"nb{i}.ipynb" for i in range(8)]
    shard_of = {nb: k for k in (1, 2, 3, 4) for nb in select_shard(notebooks, k, 4)}
    for first, second in zip(notebooks, notebooks[1:]):
        assert shard_of[first] != shard_of[second]


@pytest.mark.parametrize("value", ["0/4", "5/4", "1/0", "a/b", "3", "-1/4", "2/3/4"])
def test_main_rejects_a_bad_shard(value, tmp_path):
    good = make_notebook(tmp_path / "good.ipynb", "x = 1")
    with pytest.raises(SystemExit) as info:
        main([str(good), "--shard", value])
    assert info.value.code == 2


def test_main_runs_only_its_shard(tmp_path, capsys):
    good = make_notebook(tmp_path / "a_good.ipynb", "x = 1")
    bad = make_notebook(tmp_path / "b_bad.ipynb", "raise ValueError('boom')")
    assert main([str(good), str(bad), "--shard", "1/2"]) == 0
    out = capsys.readouterr().out
    assert "a_good.ipynb" in out
    assert "b_bad.ipynb" not in out
    assert main([str(good), str(bad), "--shard", "2/2"]) == 1


def test_main_reports_the_time_of_each_notebook(tmp_path, capsys):
    good = make_notebook(tmp_path / "good.ipynb", "x = 1")
    assert main([str(good)]) == 0
    line = next(line for line in capsys.readouterr().out.splitlines() if "good.ipynb" in line)
    assert re.match(r"ok\s+\d+\.\d s\s+\S*good\.ipynb$", line)
