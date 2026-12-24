import json
import os.path
import pytest
from fixture.application import Application
from uuid import uuid4
from model.project import Project
from pathlib import Path
from time import sleep
from urllib.request import urlopen


def load_config(file):
    project_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(project_dir, file)
    with open(config_file, encoding="utf-8") as f:
        return json.load(f)

@pytest.fixture(scope="session")
def config(request):
    settings = load_config(request.config.getoption("--target"))

    james = settings.setdefault("james", {})
    james.setdefault("host", "127.0.0.1")
    james.setdefault("port", 4555)
    james.setdefault("username", "root")

    return settings

@pytest.fixture(scope="session")
def application(request, config):
    browser = request.config.getoption("--browser")
    return Application(browser=browser, config=config)


@pytest.fixture(scope="session")
def browser_app(request,  application):
    application.start_browser()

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

@pytest.fixture
def new_project(app):
    project = Project(
        name="autotest_" + uuid4().hex[:12],
        description="Тестовый проект"
    )
    projects = app.project.get_project_list()
    assert all(item.name != project.name for item in projects)
    return project


@pytest.fixture
def existing_project(app, new_project):
    app.project.create(new_project)
    assert new_project in app.project.get_project_list()
    return new_project


@pytest.fixture
def configure_server():
    path = Path("/Applications/XAMPP/xamppfiles/htdocs/mantis/config/config_inc.php")
    backup = Path.home() / "JamesCourse" / "mantis_config.bak"

    original = path.read_bytes()

    if not original.startswith(b"<?php"):
        raise ValueError("Проверь начало config_inc.php")

    temporary = original.rstrip().removesuffix(b"?>") + b"""
// Local signup test
if (in_array($_SERVER['REMOTE_ADDR'] ?? '', ['127.0.0.1', '::1'], true)
    && time() < filemtime(__FILE__) + 600) {
    $g_signup_use_captcha = OFF;
}
"""

    with backup.open("xb") as file:
        file.write(original)

    path.write_bytes(temporary)

    try:
        url = "http://localhost/mantis/signup_page.php"

        for _ in range(10):
            with urlopen(url, timeout=5) as response:
                html = response.read()

            if b'id="signup-form"' in html and b'id="captcha-input"' not in html:
                break

            sleep(0.5)

        else:
            pytest.fail("Форма регистрации не открылась или CAPTCHA осталась")

        print("Форма регистрации открылась без CAPTCHA")

        yield

    finally:
        if path.read_bytes() != temporary:
            raise RuntimeError(
                f"Файл изменился во время теста. Копия сохранена в {backup}"
            )

        path.write_bytes(original)
        backup.unlink()

        print("Исходные настройки Mantis восстановлены")