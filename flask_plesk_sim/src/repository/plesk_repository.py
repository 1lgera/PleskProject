import xml.etree.ElementTree as ET
import base64


def parse_response(xml_response: str) -> str:
    root = ET.fromstring(xml_response)
    error = root.find('.//error')
    if error is not None:
        err_text = error.find('errtext').text
        raise RuntimeError(f"API Error: {err_text}")
    token = root.find('.//id').text
    return token

def build_login_url(host: str, port: int, token: str, user_ip: str) -> str:
    encoded_ip = base64.b64encode(user_ip.encode('utf-8')).decode('utf-8')
    return (
        f"https://{host}:{port}/enterprise/rsession_init.php"
        f"?PLESKSESSID={token}"
        f"&success_redirect_url=/admin/home"
        f"&user_ip={encoded_ip}"
    )