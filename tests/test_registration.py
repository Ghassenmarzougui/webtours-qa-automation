import uuid

def new_name(): return "u" + uuid.uuid4().hex[:8]
def created(text): return "Thank you" in text

def test_REG_FT(app): assert created(app.signup(new_name()))
def test_REG_ET(app): assert not created(app.signup(new_name(), "abc12345", "xyz12345"))
def test_REG_BT(app): assert not created(app.signup(new_name(), "a")), "1-character password accepted"
def test_REG_PT(app): assert not created(app.signup("jojo"))
