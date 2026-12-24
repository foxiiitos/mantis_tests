from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from fixture.james import JamesHelper
from fixture.session import SessionHelper
from fixture.project import ProjectHelper
from fixture.mail import MailHelper
from fixture.signup import SignupHelper
from fixture.soap import SoapHelper


class Application:

    def __init__(self, browser, config):
        self.config = config
        self.browser = browser
        self.base_url = config["web"]["base_url"].rstrip("/") + "/"
        self.webadmin = config["webadmin"]
        self.james = JamesHelper(self)
        self.mail = MailHelper(self)
        self.soap = SoapHelper(self)

    def start_browser(self):
        if self.browser == "firefox":
            self.wd = webdriver.Firefox()
        elif self.browser == "chrome":
            self.wd = webdriver.Chrome()
        else:
            raise ValueError("Неизвестный браузер: %s" % self.browser)

        self.session = SessionHelper(self)
        self.project = ProjectHelper(self)
        self.signup = SignupHelper(self)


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