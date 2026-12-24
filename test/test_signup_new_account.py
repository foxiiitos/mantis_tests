from secrets import token_hex


def test_signup_new_account(browser_app, configure_server):
    app = browser_app

    # Выходим из системы, если пользователь авторизован
    app.session.ensure_logout()

    # Генерируем данные нового пользователя
    username = "user_" + token_hex(5)
    email = username + "@localhost.localdomain"
    password = token_hex(12)

    # Создаем почтовый ящик
    app.james.ensure_user_exists(username, password)

    # Проверяем наличие почтового ящика
    assert app.james.list_users().count(username) == 1

    # Регистрируем пользователя в Mantis
    app.signup.new_user(username, email, password)

    # Проверяем возможность авторизации через SOAP
    assert app.soap.can_login(username, password)