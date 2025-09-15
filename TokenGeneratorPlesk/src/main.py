from src.config.config_loader import load_config
from src.service.service import (
    send_create_session,
    parse_response,
    build_login_url
)

if __name__ == "__main__":
    config = load_config()

    xml_response = send_create_session(
        host=config['plesk']['host'],
        port=config['plesk']['port'],
        login=config['plesk']['login'],
        password=config['plesk']['password'],
        user_ip=config['plesk']['user_ip']
    )

    token = parse_response(xml_response)

    login_url = build_login_url(
        host=config['plesk']['host'],
        port=config['plesk']['port'],
        token=token,
        user_ip=config['plesk']['user_ip']
    )
    print(f"🔗 Ссылка для входа: {login_url}")