import yaml

def load_config(path='С:\\Common\\Work\\flask_plesk_sim\\config.yml'):
    with open(path) as f:
        return yaml.safe_load(f)

def load_users(path='С:\\Common\\Work\\flask_plesk_sim\\users.yml'):
    with open(path) as f:
        data = yaml.safe_load(f)
    return {u['username']: u['password'] for u in data.get('users', [])}