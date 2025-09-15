import os
from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, send_from_directory
)
import yaml
import requests
import base64
import xml.etree.ElementTree as ET

app = Flask(__name__)
app.secret_key = 'replace_with_a_random_secret_key'

with open('users.yml', 'r', encoding='utf-8') as f:
    users = yaml.safe_load(f)

with open('config.yml', 'r', encoding='utf-8') as f:
    cfg = yaml.safe_load(f)
plesk_cfg = cfg['plesk']

logo_path = os.path.join(os.path.dirname(__file__), 'resources', 'hbby.jpg')
with open(logo_path, 'rb') as img:
    logo_b64 = base64.b64encode(img.read()).decode('utf-8')

def send_create_session(host, port, login, password, user_ip):

    url = f"https://{host}:{port}/enterprise/control/agent.php"
    headers = {
        "Content-Type": "text/xml",
        "HTTP_AUTH_LOGIN": login,
        "HTTP_AUTH_PASSWD": password
    }
    encoded_ip = base64.b64encode(user_ip.encode()).decode()
    data = f"""<packet version="1.6.9.1">
  <server>
    <create_session>
      <login>{login}</login>
      <data>
        <user_ip>{encoded_ip}</user_ip>
        <source_server></source_server>
      </data>
    </create_session>
  </server>
</packet>"""
    resp = requests.post(url, headers=headers, data=data, verify=False)
    resp.raise_for_status()
    return resp.text

def parse_token(xml_text):
    root = ET.fromstring(xml_text)
    err = root.find('.//error')
    if err is not None:
        msg = err.find('errtext').text
        raise RuntimeError(f"Plesk API error: {msg}")
    return root.find('.//id').text

def build_plesk_url(host, port, token, user_ip):
    encoded_ip = base64.b64encode(user_ip.encode()).decode()
    return (
        f"https://{host}:{port}/enterprise/rsession_init.php"
        f"?PLESKSESSID={token}"
        f"&success_redirect_url=/admin/home"
        f"&user_ip={encoded_ip}"
    )

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('auth'))
        return f(*args, **kwargs)
    return decorated

@app.route('/resources/<path:filename>')
def resources(filename):
    return send_from_directory('resources', filename)

@app.route('/', methods=['GET', 'POST'])
def auth():
    if request.method == 'POST':
        email = request.form.get('email')
        pwd = request.form.get('password')
        if email in users and users[email] == pwd:
            session['user'] = email
            return redirect(url_for('dashboard'))
        flash('Неверный email или пароль', 'error')
    return render_template('auth.html', logo_data=logo_b64)

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', logo_data=logo_b64)

@app.route('/plesk-login')
@login_required
def plesk_login():
    client_ip = request.remote_addr
    try:
        xml_resp = send_create_session(
            host=plesk_cfg['host'],
            port=plesk_cfg['port'],
            login=plesk_cfg['login'],
            password=plesk_cfg['password'],
            user_ip=client_ip
        )
        token = parse_token(xml_resp)
        url = build_plesk_url(
            host=plesk_cfg['host'],
            port=plesk_cfg['port'],
            token=token,
            user_ip=client_ip
        )
        return redirect(url)
    except Exception as e:
        flash(f"Ошибка при подключении к Plesk: {e}", 'error')
        return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('auth'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)