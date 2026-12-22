import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
INSTANCE_DIR=Path(os.getenv('HUMANTRACE_INSTANCE', BASE_DIR/'instance'))
DB_PATH=Path(os.getenv('HUMANTRACE_DB', INSTANCE_DIR/'humantrace.sqlite3'))
SECRET_PATH=INSTANCE_DIR/'secret.key'

def load_key():
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    env=os.getenv('HUMANTRACE_SIGNING_KEY')
    if env: return env.encode()
    if SECRET_PATH.exists(): return SECRET_PATH.read_bytes()
    import secrets
    key=secrets.token_bytes(32); SECRET_PATH.write_bytes(key); return key
