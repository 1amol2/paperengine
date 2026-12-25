import pytest

from paperengine import __version__
from paperengine.cli import main


def test_version(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["paperengine", "--version"],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 0

    captured = capsys.readouterr()

    assert captured.out.strip() == f"paperengine {__version__}"


def test_help(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["paperengine", "--help"],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 0

    captured = capsys.readouterr()

    assert "usage: paperengine" in captured.out
