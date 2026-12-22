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

 @app.before_request
 def csrf():
  if request.method in ('POST','PUT','DELETE') and request.path.startswith('/api/') and not request.path.startswith('/api/v1/'):
   token=request.headers.get('X-CSRF-Token') or request.form.get('csrf')
   if not token or token!=session.get('csrf'): abort(403)

 @app.after_request
 def headers(r):
  r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Frame-Options']='SAMEORIGIN'; r.headers['Referrer-Policy']='strict-origin-when-cross-origin'; r.headers['Content-Security-Policy']="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"; return r

 @app.context_processor
 def ctx():
  session.setdefault('csrf',secrets.token_urlsafe(24)); return {'csrf_token':session['csrf']}

 @app.route('/')
 def index(): return render_template('index.html',certificates=list_certificates(app.config['DB_PATH']),documents=list_documents(app.config['DB_PATH']))

 @app.route('/privacy')
 def privacy(): return render_template('privacy.html')

 @app.route('/editor')
 def editor(): return render_template('editor.html',doc=None)

 @app.route('/editor/<doc_id>')
 def edit(doc_id): return render_template('editor.html',doc=get_document(doc_id,app.config['DB_PATH']))

 @app.route('/api/documents/save',methods=['POST'])
 def save():
  d=request.get_json(force=True); 
  if not d.get('consent_accepted'): return jsonify(error='consent_required'),400
  did=d.get('id') or 'DOC-'+secrets.token_hex(4).upper(); now=datetime.datetime.utcnow().isoformat(); c=connect(app.config['DB_PATH']); c.execute('INSERT OR REPLACE INTO documents VALUES (?,?,?,?,?,?,?,?,?,?)',(did,d.get('title','Без названия'),d.get('author','Аноним'),d.get('category','Академическая работа'),d.get('context',''),d.get('privacy_mode','full'),d.get('content',''),json.dumps(d.get('telemetry',{}),ensure_ascii=False),now,1)); c.commit(); c.close(); return jsonify(id=did)

 @app.route('/api/score/preview',methods=['POST'])
 def preview(): return jsonify(evaluate_telemetry(request.get_json(force=True).get('telemetry',{})))
 return app
