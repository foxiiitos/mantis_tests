import re

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class SignupHelper:

    def __init__(self, app):
        self.app = app
        self.wait = WebDriverWait(app.wd, 10)

    def new_user(self, username, email, password):
        wd = self.app.wd

        # Открываем страницу регистрации
        wd.get(self.app.base_url + "signup_page.php")

        # Заполняем форму регистрации
        wd.find_element(By.NAME, "username").send_keys(username)
        wd.find_element(By.NAME, "email").send_keys(email)

        wd.find_element(
            By.CSS_SELECTOR, "#signup-form [type='submit']"
        ).click()

        # Получаем письмо с подтверждением регистрации
        subjects = (
            "[MantisBT] Регистрация учётной записи",
            "[MantisBT] Account registration",
        )

        mail = self.app.mail.get_mail(
            username, password, subjects
        )

        # Получаем ссылку из письма
        url = self.extract_confirmation_url(mail)

        # Переходим по ссылке
        wd.get(url)

        # Устанавливаем пароль
        self.wait.until(
            EC.visibility_of_element_located(
                (By.NAME, "password")
            ),
            "По ссылке из письма не открылась форма установки пароля"
        ).send_keys(password)

        wd.find_element(
            By.NAME, "password_confirm"
        ).send_keys(password)

        # Сохраняем изменения
        submit = wd.find_element(
            By.CSS_SELECTOR, "#account-update-form [type='submit']"
        )

        submit.click()
        self.wait.until(EC.staleness_of(submit))

    def extract_confirmation_url(self, text):
        pattern = (
            re.escape(self.app.base_url)
            + r"verify\.php\?id=\d+&confirm_hash=[\w-]+"
        )

        match = re.search(pattern, text)

        if not match:
            raise AssertionError(
                "В письме нет ссылки подтверждения для этого Mantis"
            )

        return match.group(0)