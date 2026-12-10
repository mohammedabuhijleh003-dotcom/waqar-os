from command_center.core.modules import MODULES, get_modules


EXPECTED = {
    "overview","security","arsenal","ctf","offensive_ops","recon_scanning","defense_ops","workspace","vault","network","storage",
    "gaming","privacy","apps","maintenance","logs","backup","policy","audit","docs"
}


def test_20_modules_registered():
    mods = get_modules()
    assert len(mods) == 20
    keys = {m.key for m in mods}
    assert keys == EXPECTED
    names = [m.name for m in mods]
    assert len(names) == len(set(names))
    for m in mods:
        assert m.key and m.name and m.description
