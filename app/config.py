import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
INSTANCE_DIR=Path(os.getenv('HUMANTRACE_INSTANCE', BASE_DIR/'instance'))
DB_PATH=Path(os.getenv('HUMANTRACE_DB', INSTANCE_DIR/'humantrace.sqlite3'))
SECRET_PATH=INSTANCE_DIR/'secret.key'

