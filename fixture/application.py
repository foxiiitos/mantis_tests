from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from fixture.session import SessionHelper
from fixture.project import ProjectHelper

class Application:

    def __init__(self, browser, base_url, webadmin):
        if browser == "firefox":
            self.wd = webdriver.Firefox()
        elif browser == "chrome":
            self.wd = webdriver.Chrome()
        else:
            raise ValueError("Неизвестный браузер: %s" % browser)

        self.base_url = base_url.rstrip("/") + "/"
        self.webadmin = webadmin
        self.session = SessionHelper(self)
        self.project = ProjectHelper(self)

    def open_home_page(self):
        self.wd.get(self.base_url)

    def is_valid(self):
        try:
            self.wd.current_url
            return True
        except WebDriverException:
            return False

    def destroy(self):
        self.wd.quit()