from hajz import config


def test_env_file_is_parsed(tmp_path):
    env = tmp_path / ".env"
    env.write_text("# local\nHAJZ_PORT=9090\nHAJZ_STAFF_KEY=\"abc\"\n\nnot a setting\n", encoding="utf-8")
    assert config.read_env_file(env) == {"HAJZ_PORT": "9090", "HAJZ_STAFF_KEY": "abc"}


def test_environment_wins_over_file(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("HAJZ_PORT=9090\n", encoding="utf-8")
    monkeypatch.setenv("HAJZ_PORT", "7070")
    monkeypatch.delenv("HAJZ_DB", raising=False)
    settings = config.load(env)
    assert settings.port == 7070
    assert settings.database == "hajz.sqlite"
