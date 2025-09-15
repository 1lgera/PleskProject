import base64
import requests
from urllib3.exceptions import InsecureRequestWarning


def send_create_session(host: str, port: int, login: str, password: str, user_ip: str) -> str:
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
    url = f"https://{host}:{port}/enterprise/control/agent.php"
    headers = {
        "Content-Type": "text/xml",
        "HTTP_AUTH_LOGIN": login,
        "HTTP_AUTH_PASSWD": password
    }
    encoded_ip = base64.b64encode(user_ip.encode('utf-8')).decode('utf-8')
    data = f"""
<packet version=\"1.6.9.1\">
  <server>
    <create_session>
      <login>{login}</login>
      <data>
        <user_ip>{encoded_ip}</user_ip>
        <source_server></source_server>
      </data>
    </create_session>
  </server>
</packet>
""".strip()
    response = requests.post(url, headers=headers, data=data, verify=False)
    response.raise_for_status()
    return response.text