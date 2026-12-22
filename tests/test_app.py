import pytest
from app import create_app
from app.db import get_certificate

@pytest.fixture
def app(tmp_path): return create_app({'TESTING':True,'DB_PATH':str(tmp_path/'t.db'),'SIGNING_KEY':b'x'*32})

@pytest.fixture
def client(app): return app.test_client()

def payload(mode='full', consent=True): return {'title':'T','author':'A','privacy_mode':mode,'content':'hello world','telemetry':{'typed_chars':11,'intervals':[100,300,200],'active_seconds':10,'snapshots':[{'text':'hello'}]},'consent_accepted':consent}

def csrf(client):
    with client.session_transaction() as s: s['csrf']='token'
    return {'X-CSRF-Token':'token'}

def test_home(client): assert client.get('/').status_code == 200

def test_editor(client): assert client.get('/editor').status_code == 200

def test_privacy(client): assert client.get('/privacy').status_code == 200

def test_404(client): assert client.get('/missing').status_code == 404

def test_headers(client): assert client.get('/').headers['X-Content-Type-Options'] == 'nosniff'

def test_save_requires_consent(client): assert client.post('/api/documents/save',json=payload(consent=False),headers=csrf(client)).status_code == 400

def test_save_csrf(client): assert client.post('/api/documents/save',json=payload()).status_code == 403

def issue_cert(client): return client.post('/api/certificates/issue',json=payload(),headers=csrf(client)).get_json()['cert_id']

def test_cert_and_verify(client):
    cid=issue_cert(client); assert client.get('/cert/'+cid).status_code == 200; assert client.get('/api/v1/certificates/'+cid+'/verify').json['integrity']

def test_compare(client):
    cid=issue_cert(client); assert client.post('/api/v1/certificates/'+cid+'/compare',json={'text':'hello world'}).json['match']

def test_export(client):
    cid=issue_cert(client); assert client.get('/api/v1/certificates/'+cid+'/export').status_code == 200

@pytest.mark.parametrize('mode',['full','metrics_only','hash_only'])
def test_modes(client,mode):
    cid=client.post('/api/certificates/issue',json=payload(mode),headers=csrf(client)).get_json()['cert_id']; r=get_certificate(cid,client.application.config['DB_PATH']); assert (r['final_text'] is None) == (mode=='hash_only')

def test_revoke(client):
    cid=issue_cert(client); assert client.post('/api/certificates/'+cid+'/revoke',headers=csrf(client)).json['ok']; assert get_certificate(cid,client.application.config['DB_PATH'])['status']=='REVOKED'

def test_compare_revoked(client):
    cid=issue_cert(client); client.post('/api/certificates/'+cid+'/revoke',headers=csrf(client)); assert client.post('/api/v1/certificates/'+cid+'/compare',json={'text':'x'}).status_code == 410
