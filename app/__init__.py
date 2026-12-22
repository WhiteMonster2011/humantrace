import secrets,json,datetime
from flask import Flask,render_template,request,jsonify,redirect,url_for,session,abort,make_response
from .config import DB_PATH,load_key
from .db import *
from .crypto import *
from .scoring import evaluate_telemetry

def create_app(test_config=None):
 app=Flask(__name__,template_folder='templates',static_folder='static'); app.secret_key=secrets.token_hex(16); app.config.update(DB_PATH=str(DB_PATH),SIGNING_KEY=load_key())
 if test_config: app.config.update(test_config)
 init_db(app.config['DB_PATH'])
 return app
