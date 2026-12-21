import os, time, uuid
from datetime import date, timedelta
import pytest
from playwright.sync_api import sync_playwright

BASE = os.getenv("BASE_URL", "http://127.0.0.1:1080")
CARD = "4111111111111111"

class App:
    def __init__(self, page):
        self.page, self.urls, self.dialogs = page, [], []
        page.on("request", lambda r: self.urls.append(r.url))
        page.on("dialog", lambda d: (self.dialogs.append(d.message), d.accept()))
        body = page.frame_locator("frame[name=body]")
        self.nav = body.frame_locator("frame[name=navbar]")
        self.info = body.frame_locator("frame[name=info]")
        self.home()

    def home(self):
        self.page.goto(BASE + "/WebTours/index.htm")
        self.page.wait_for_load_state("networkidle")

    def settle(self):
        self.page.wait_for_timeout(500)
        self.page.wait_for_load_state("networkidle")

    def text(self):
        self.settle()
        return " ".join(f.inner_text("body") for f in self.page.frames
                        if f.name in ("info", "navbar", "body") and f.locator("body").count())

    def signup(self, user, pwd="Passw0rd1", confirm=None):
        self.info.get_by_text("sign up now").click()
        for name, value in [("username", user), ("password", pwd),
                            ("passwordConfirm", pwd if confirm is None else confirm),
                            ("firstName", "Test"), ("lastName", "User"),
                            ("address1", "1 Street"), ("address2", "City")]:
            self.info.locator(f"input[name={name}]").fill(value)
        self.info.locator("input[name=register]").click()
        return self.text()

    def login(self, user="jojo", pwd="bean"):
        self.nav.locator("input[name=username]").fill(user)
        self.nav.locator("input[name=password]").fill(pwd)
        self.nav.locator("input[name=login]").click()
        self.settle()

    def signed_in(self):
        return self.nav.locator("img[alt*='Itinerary']").count() > 0

    def new_user(self):
        user = "u" + uuid.uuid4().hex[:8]
        self.home(); self.signup(user); self.home(); self.login(user, "Passw0rd1")
        return user

    def search(self, depart="Denver", arrive="London", passengers="1"):
        self.nav.locator("img[alt*='Search Flights']").click()
        f = self.info
        f.locator("select[name=depart]").select_option(depart)
        f.locator("select[name=arrive]").select_option(arrive)
        f.locator("input[name=departDate]").fill((date.today() + timedelta(10)).strftime("%m/%d/%Y"))
        f.locator("input[name=returnDate]").fill((date.today() + timedelta(12)).strftime("%m/%d/%Y"))
        f.locator("input[name=numPassengers]").fill(passengers)
        f.locator("input[name=findFlights]").click()
        self.settle()

    def has_flights(self):
        return self.info.locator("input[name=outboundFlight][type=radio]").count() > 0

    def pay(self, card=CARD, save=False):
        self.info.locator("input[name=reserveFlights]").click()
        self.info.locator("input[name=creditCard]").fill(card)
        self.info.locator("input[name=expDate]").fill("12/30")
        if save: self.info.locator("input[name=saveCC]").check()
        self.info.locator("input[name=buyFlights]").click()
        return self.text()

    def book(self, **kw):
        self.search(); return self.pay(**kw)

    def itinerary(self):
        self.nav.locator("img[alt*='Itinerary']").click()
        return self.text()

@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=os.getenv("HEADED") != "1")
        yield b
        b.close()

@pytest.fixture
def make_app(browser, request):
    contexts = []
    def make():
        c = browser.new_context(); c.set_default_timeout(8000); contexts.append(c)
        return App(c.new_page())
    yield make
    failed = getattr(request.node, "rep_call", None) and request.node.rep_call.failed
    for n, c in enumerate(contexts):
        if failed:
            os.makedirs("evidence", exist_ok=True)
            c.pages[0].screenshot(path=f"evidence/{request.node.name}_{n}.png")
        c.close()

@pytest.fixture
def app(make_app):
    return make_app()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
