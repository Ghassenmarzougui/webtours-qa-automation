def booked(app):
    user = app.new_user(); app.book(); return user

def has_flight(text): return "Total Charge" in text

def test_ITI_FT(app):
    booked(app); assert has_flight(app.itinerary())
def test_ITI_ET(app):
    booked(app); app.itinerary()
    app.info.locator("input[name=removeFlights]").click()
    assert has_flight(app.text()), "booking removed with nothing selected"
def test_ITI_BT(app):
    booked(app); app.itinerary()
    app.info.locator("input[name=removeAllFlights]").click()
    assert not has_flight(app.text())
def test_ITI_PT(make_app):
    victim = booked(make_app())
    attacker = make_app(); me = attacker.new_user()
    ctx = attacker.page.context
    jar = {c["name"]: c for c in ctx.cookies()}
    cookie = jar["MTUserInfo"]
    # hash is derived from the username, so compute the victim's
    h = len(victim)
    for ch in victim: h = ((h << 5) ^ ord(ch)) & 0xFFFFFFFF
    parts = cookie["value"].split("&")
    for i in range(0, len(parts) - 1, 2):
        if parts[i] == "username": parts[i + 1] = victim
        if parts[i] == "hash": parts[i + 1] = str(h & 127)
    cookie["value"] = "&".join(parts)
    ctx.add_cookies([cookie])
    assert not has_flight(attacker.itinerary()), "another user's itinerary is readable"
