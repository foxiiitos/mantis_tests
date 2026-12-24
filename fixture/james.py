import json
import re
from contextlib import contextmanager
from pathlib import Path
from telnetlib import Telnet


class JamesHelper:

    def __init__(self, app):
        self.app = app

    @contextmanager
    def open_session(self):
        config = self.app.config["james"]
        host = config["host"]

        if host not in ("127.0.0.1", "localhost"):
            raise ValueError("Для учебного James используй 127.0.0.1")

        path = Path.home() / "JamesCourse" / "credentials.json"

        with path.open(encoding="utf-8") as file:
            admin_password = json.load(file)["admin_password"]

        with Telnet(host, int(config["port"]), timeout=5) as telnet:
            session = self.Session(telnet)
            session.login(config["username"], admin_password)
            yield session
            session.quit()

    def ensure_user_exists(self, username, password):
        if not re.fullmatch(r"[a-zA-Z0-9._-]+", username):
            raise ValueError("Некорректное имя пользователя")

        if not re.fullmatch(r"[!-~]+", password):
            raise ValueError("Некорректный пароль")

        with self.open_session() as session:
            if session.is_user_registered(username):
                session.reset_password(username, password)
            else:
                session.create_user(username, password)

    def list_users(self):
        with self.open_session() as session:
            return session.list_users()

    class Session:

        def __init__(self, telnet):
            self.telnet = telnet

        def write(self, text):
            self.telnet.write((text + "\r\n").encode("ascii"))

        def read_line(self):
            line = self.telnet.read_until(b"\n", timeout=5)

            if not line.endswith(b"\n"):
                raise TimeoutError("James не ответил за 5 секунд")

            return line.decode("ascii").strip()

        def expect_line(self, expected):
            if self.read_line() != expected:
                raise RuntimeError(
                    f"Не получен ожидаемый ответ James: {expected}"
                )

        def login(self, username, password):
            if not self.read_line().startswith(
                    "JAMES Remote Administration Tool"):
                raise RuntimeError("Не удалось подключиться к James")

            self.expect_line("Please enter your login and password")
            self.expect_line("Login id:")
            self.write(username)
            self.expect_line("Password:")
            self.write(password)

            if self.read_line() != (
                    f"Welcome {username}. HELP for a list of commands"):
                raise RuntimeError("Не удалось авторизоваться в James")

        def is_user_registered(self, username):
            self.write(f"verify {username}")
            answer = self.read_line()

            if answer == f"User {username} exists":
                return True

            if answer == f"User {username} does not exist":
                return False

            raise RuntimeError("Неожиданный ответ James")

        def create_user(self, username, password):
            self.write(f"adduser {username} {password}")
            self.expect_line(f"User {username} added")

        def reset_password(self, username, password):
            self.write(f"setpassword {username} {password}")
            self.expect_line(f"Password for {username} reset")

        def list_users(self):
            self.write("listusers")
            header = self.read_line()

            if not header.startswith("Existing accounts "):
                raise RuntimeError("Не удалось получить количество ящиков")

            count = int(header.split()[-1])
            users = []

            for _ in range(count):
                line = self.read_line()

                if not line.startswith("user: "):
                    raise RuntimeError("Ошибка получения пользователей")

                users.append(line[6:])

            return users

        def quit(self):
            self.write("quit")
            self.expect_line("Bye")