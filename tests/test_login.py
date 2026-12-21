def test_LOG_FT(app):
    app.login(); assert app.signed_in()
def test_LOG_ET(app):
    app.login(pwd="wrong")
    assert "invalid" in app.text().lower() or "incorrect" in app.text().lower()
    assert not app.signed_in()
def test_LOG_BT(app):
    app.login("", ""); assert not app.signed_in()
def test_LOG_PT(app):
    app.login(pwd="wrongpass1")
    assert not any("wrongpass1" in u for u in app.urls), "password sent in a URL"
