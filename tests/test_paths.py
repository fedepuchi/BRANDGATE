from gatepilot.paths import default_home


def test_env_wins(tmp_path, monkeypatch):
    monkeypatch.setenv("GATEPILOT_HOME", str(tmp_path / "otra"))
    assert default_home() == tmp_path / "otra"


def test_new_name_by_default_but_keeps_the_old_folder_if_it_is_the_only_one(tmp_path, monkeypatch):
    monkeypatch.delenv("GATEPILOT_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    assert default_home() == tmp_path / "BrandGate"
    (tmp_path / "GatePilot").mkdir()
    assert default_home() == tmp_path / "GatePilot"
    (tmp_path / "BrandGate").mkdir()
    assert default_home() == tmp_path / "BrandGate"
