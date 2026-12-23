

def test_login(browser_app):
    admin = browser_app.webadmin
    browser_app.session.ensure_logout()

    browser_app.session.login(admin["username"], admin["password"])

    assert browser_app.session.is_logged_in_as(admin["username"])


def test_logout(app):
    app.session.logout()

    assert not app.session.is_logged_in()