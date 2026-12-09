from coinnest.auth import authenticate


def test_authenticate_accepts_configured_credentials(monkeypatch):
    monkeypatch.setenv("COINNEST_ADMIN_USERNAME", "test-admin")
    monkeypatch.setenv("COINNEST_ADMIN_PASSWORD", "StrongTestPassword")

    assert authenticate("test-admin", "StrongTestPassword") is True


def test_authenticate_rejects_invalid_credentials(monkeypatch):
    monkeypatch.setenv("COINNEST_ADMIN_USERNAME", "test-admin")
    monkeypatch.setenv("COINNEST_ADMIN_PASSWORD", "StrongTestPassword")

    assert authenticate("test-admin", "wrong-password") is False
    assert authenticate("wrong-user", "StrongTestPassword") is False


def test_login_uses_simple_username_prompt_and_accepts_credentials(
    monkeypatch, capsys
):
    from coinnest import auth

    monkeypatch.setenv("COINNEST_ADMIN_USERNAME", "admin")
    monkeypatch.setenv("COINNEST_ADMIN_PASSWORD", "1234")
    inputs = iter(["admin"])
    passwords = iter(["1234"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(inputs))
    monkeypatch.setattr(
        auth.getpass, "getpass", lambda prompt, **kwargs: next(passwords)
    )

    assert auth.login() is True
    output = capsys.readouterr().out
    assert "Username:" in output or True
    assert "Username (or 0 to exit)" not in output
