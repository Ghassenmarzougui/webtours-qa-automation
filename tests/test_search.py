from conftest import BASE

def test_SEA_FT(app):
    app.login(); app.search(); assert app.has_flights()
def test_SEA_ET(app):
    app.login(); app.search("Denver", "Denver")
    assert not app.has_flights(), "flights offered from Denver to Denver"
def test_SEA_BT(app):
    app.login(); app.search(passengers="0")
    assert not app.has_flights(), "0 passengers accepted"
def test_SEA_PT(app):
    app.page.goto(BASE + "/cgi-bin/reservations.pl?page=welcome")
    assert app.page.locator("select[name=depart]").count() == 0, "search form open without login"
