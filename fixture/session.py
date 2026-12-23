from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class SessionHelper:

    username_field = (By.ID, "username")
    password_field = (By.ID, "password")
    submit_button = (By.CSS_SELECTOR, "#login-form input[type='submit']")
    user_menu = (By.CSS_SELECTOR, "span.user-info")
    logout_link = (By.CSS_SELECTOR, "ul.user-menu a[href$='logout_page.php']")

    def __init__(self, app):
        self.app = app
        self.wait = WebDriverWait(app.wd, 10)

    def login(self, username, password):
        self.app.open_home_page()

        # Вводим логин
        login_field = self.wait.until(
            EC.element_to_be_clickable(self.username_field)
        )
        login_field.clear()
        login_field.send_keys(username)

        self.wait.until(
            EC.element_to_be_clickable(self.submit_button)
        ).click()

        # Вводим пароль
        password_field = self.wait.until(
            EC.element_to_be_clickable(self.password_field)
        )
        password_field.clear()
        password_field.send_keys(password)

        self.wait.until(
            EC.element_to_be_clickable(self.submit_button)
        ).click()

        # Ожидаем появления имени пользователя
        self.wait.until(
            EC.visibility_of_element_located(self.user_menu),
            "После ввода пароля не появилось меню пользователя. Проверь вход вручную."
        )

    def get_logged_user(self):
        elements = self.app.wd.find_elements(*self.user_menu)
        if elements and elements[0].is_displayed():
            return elements[0].text.strip()
        return None

    def is_logged_in(self):
        return self.get_logged_user() is not None

    def is_logged_in_as(self, username):
        return self.get_logged_user() == username

    def ensure_login(self, username, password):
        if self.is_logged_in_as(username):
            return
        self.ensure_logout()
        self.login(username, password)
        if not self.is_logged_in_as(username):
            raise AssertionError("Mantis открыл сессию другого пользователя")

    def ensure_logout(self):
        if self.is_logged_in():
            self.logout()

    def logout(self):
        self.wait.until(
            EC.element_to_be_clickable(self.user_menu)
        ).click()

        self.wait.until(
            EC.element_to_be_clickable(self.logout_link)
        ).click()

        self.wait.until(
            EC.visibility_of_element_located(self.username_field),
            "После выхода не появилось поле имени пользователя"
        )