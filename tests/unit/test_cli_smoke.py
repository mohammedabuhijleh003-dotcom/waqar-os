import json
from command_center.app.cli import main


def test_cli_status(capsys):
    code = main(["status"])
    out = capsys.readouterr().out
    data = json.loads(out)
    assert code == 0
    assert "summary" in data
    assert "items" in data


def test_cli_divisions(capsys):
    code = main(["divisions", "--repo", "."])
    out = capsys.readouterr().out
    data = json.loads(out)
    assert code == 0
    assert data["count"] == 17
