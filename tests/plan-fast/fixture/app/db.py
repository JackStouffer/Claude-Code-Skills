_USERS = {1: {"id": 1, "org_id": 10}, 2: {"id": 2, "org_id": 10}}
_KEYS = {"k-abc": {"id": 7, "org_id": 10}}


def get_user(user_id):
    return _USERS.get(user_id)


def get_api_key(token):
    return _KEYS.get(token)


def fetch_rows(org_id):
    return [{"org_id": org_id, "n": i} for i in range(3)]
