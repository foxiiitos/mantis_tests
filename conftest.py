import json
import os.path
import pytest

from fixture.application import Application


def load_config(file):
    project_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(project_dir, file)
    with open(config_file, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def browser_app(request):
    browser = request.config.getoption("--browser")
    config = load_config(request.config.getoption("--target"))

    application = Application(
        browser=browser,
        base_url=config["web"]["base_url"],
        webadmin=config["webadmin"]
    )

    def fin():
        try:
            if application.is_valid():
                application.session.ensure_logout()
        finally:
            application.destroy()

    request.addfinalizer(fin)
    return application


@pytest.fixture
def app(browser_app):
    admin = browser_app.webadmin
    browser_app.session.ensure_login(
        admin["username"], admin["password"]
    )
    return browser_app


def pytest_addoption(parser):
    parser.addoption("--browser", choices=["firefox", "chrome"],
                     default="firefox")
    parser.addoption("--target", action="store",
                     default="target.json")