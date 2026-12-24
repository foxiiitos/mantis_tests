import poplib
import time
from email import policy
from email.parser import BytesParser


class MailHelper:

    def __init__(self, app):
        self.app = app

    def get_mail(self, username, password, subjects):
        james = self.app.config["james"]
        port = int(james.get("pop3_port", 1110))

        for attempt in range(5):
            pop = poplib.POP3(james["host"], port, timeout=5)

            try:
                pop.user(username)
                pop.pass_(password)
                count = pop.stat()[0]

                for number in range(count, 0, -1):
                    lines = pop.retr(number)[1]

                    message = BytesParser(
                        policy=policy.default
                    ).parsebytes(b"\r\n".join(lines))

                    if message["Subject"] in subjects:
                        body = message.get_body(
                            preferencelist=("plain",)
                        )

                        if body is None:
                            raise AssertionError(
                                "В письме нет текстовой части"
                            )

                        return body.get_content()

            finally:
                pop.quit()

            if attempt < 4:
                time.sleep(3)

        raise AssertionError(
            f"Не найдено письмо о регистрации для {username}"
        )