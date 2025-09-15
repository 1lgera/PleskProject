import sys
sys.path.append("../..")

import src.agent.agent as agent
import src.repository.plesk_repository as repo
import src.config.config_loader as config_loader

def load_config() -> dict:
    return config_loader.load_config()


def send_create_session(host: str, port: int, login: str, password: str, user_ip: str) -> str:
    return agent.send_create_session(host, port, login, password, user_ip)


def parse_response(xml_response: str) -> str:
    return repo.parse_response(xml_response)


def build_login_url(host: str, port: int, token: str, user_ip: str) -> str:
    return repo.build_login_url(host, port, token, user_ip)