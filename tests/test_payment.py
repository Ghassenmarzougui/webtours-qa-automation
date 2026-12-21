from urllib.parse import unquote
from conftest import CARD

def confirmed(text): return "Thank you for booking" in text or "Invoice" in text

def ready(app):
    app.new_user(); app.search()

def test_PAY_FT(app):
    ready(app); assert confirmed(app.pay())
def test_PAY_ET(app):
    ready(app); assert not confirmed(app.pay("abcd")), "letters accepted as card number"
def test_PAY_BT(app):
    ready(app); assert not confirmed(app.pay("1")), "1-digit card accepted"
def test_PAY_PT(app):
    ready(app); app.pay(save=True)
    cookies = unquote(str(app.page.context.cookies()))
    assert CARD not in cookies, "card number stored in clear text in a cookie"
