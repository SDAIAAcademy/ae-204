from booking import config


def test_env_file_is_parsed(tmp_path):
    env = tmp_path / ".env"
    env.write_text("# local\nBOOKING_PORT=9090\nBOOKING_STAFF_KEY=\"abc\"\n\nnot a setting\n", encoding="utf-8")
    assert config.read_env_file(env) == {"BOOKING_PORT": "9090", "BOOKING_STAFF_KEY": "abc"}


def test_environment_wins_over_file(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("BOOKING_PORT=9090\n", encoding="utf-8")
    monkeypatch.setenv("BOOKING_PORT", "7070")
    monkeypatch.delenv("BOOKING_DB", raising=False)
    settings = config.load(env)
    assert settings.port == 7070
    assert settings.database == "booking.sqlite"
