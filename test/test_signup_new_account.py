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

    # Выходим из системы после подтверждения регистрации
    app.open_home_page()
    app.session.ensure_logout()

    # Авторизуемся под новым пользователем
    app.session.login(username, password)

    # Проверяем успешную авторизацию
    assert app.session.is_logged_in_as(username)

    # Выходим из системы
    app.session.logout()