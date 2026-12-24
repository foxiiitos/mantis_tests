from secrets import token_hex


def test_signup_new_account(application, configure_server):
    username = "mantis_signup_qa"
    password = token_hex(12)

    application.james.ensure_user_exists(username, password)

    users = application.james.list_users()

    assert users.count(username) == 1