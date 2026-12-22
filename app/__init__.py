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

 @app.route('/api/certificates/issue',methods=['POST'])
 def issue():
  d=request.get_json(force=True)
  if not d.get('consent_accepted'): return jsonify(error='consent_required'),400
  t=d.get('telemetry',{}); ev=evaluate_telemetry(t); cid='HT-'+secrets.token_hex(3).upper(); created=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'); mode=d.get('privacy_mode','full'); text=d.get('content',''); th=sha256_text(text); tj=canonical_json(t); telh=telemetry_hash(t); final=text if mode!='hash_only' else None; snaps=json.dumps(t.get('snapshots')) if mode=='full' else None; timeline=json.dumps(t.get('timeline')) if mode=='full' else None; sig=sign(app.config['SIGNING_KEY'],cid,created,th,telh,ev['total_score']); did=d.get('document_id'); c=connect(app.config['DB_PATH']); c.execute('INSERT INTO certificates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(cid,did,created,d.get('title','Без названия'),d.get('author','Аноним'),d.get('category','Академическая работа'),d.get('context',''),mode,final,th,tj,telh,snaps,timeline,ev['total_score'],ev['verdict_code'],json.dumps(ev['breakdown'],ensure_ascii=False),json.dumps(ev['flags'],ensure_ascii=False),json.dumps(ev['metrics'],ensure_ascii=False),sig,'ACTIVE')); 
  if mode=='hash_only' and did: c.execute('DELETE FROM documents WHERE id=?',(did,))
  c.commit(); c.close(); return jsonify(cert_id=cid,url=url_for('certificate',cert_id=cid,_external=False),**ev)

 @app.route('/cert/<cert_id>')
 def certificate(cert_id):
  row=get_certificate(cert_id,app.config['DB_PATH']);
  if not row: abort(404)
  valid=row['status']=='ACTIVE' and verify_signature(app.config['SIGNING_KEY'],row)
  return render_template('certificate.html',cert=row,valid=valid,breakdown=json.loads(row['breakdown_json']),flags=json.loads(row['flags_json']),metrics=json.loads(row['metrics_json']))

 @app.route('/verify',methods=['GET','POST'])
 def verify(): return redirect(url_for('certificate',cert_id=request.values.get('cert_id'))) if request.values.get('cert_id') else render_template('index.html',certificates=list_certificates(app.config['DB_PATH']),documents=[])

 @app.route('/api/certificates/<cert_id>/revoke',methods=['POST'])
 def revoke(cert_id):
  c=connect(app.config['DB_PATH']); c.execute("UPDATE certificates SET status='REVOKED',final_text=NULL,telemetry_json=NULL,snapshots_json=NULL,timeline_json=NULL WHERE cert_id=?",(cert_id,)); c.execute('DELETE FROM documents WHERE id=(SELECT document_id FROM certificates WHERE cert_id=?)',(cert_id,)); c.commit(); c.close(); return jsonify(ok=True)

 @app.route('/api/v1/certificates/<cert_id>/verify')
 def api_verify(cert_id):
  r=get_certificate(cert_id,app.config['DB_PATH']);
  if not r: return jsonify(error='not_found'),404
  return jsonify(cert_id=cert_id,status=r['status'],integrity=verify_signature(app.config['SIGNING_KEY'],r),total_score=r['total_score'],verdict_code=r['verdict_code'],text_sha256=r['text_sha256'],breakdown=json.loads(r['breakdown_json']),flags=json.loads(r['flags_json']),metrics=json.loads(r['metrics_json']))

 @app.route('/api/v1/certificates/<cert_id>/compare',methods=['POST'])
 def compare(cert_id):
  r=get_certificate(cert_id,app.config['DB_PATH']);
  if not r:return jsonify(error='not_found'),404
  if r['status']=='REVOKED':return jsonify(error='revoked'),410
  text=request.get_json(force=True).get('text',''); sim,delta=similarity(text,r['final_text'] or ''); return jsonify(match=sha256_text(text)==r['text_sha256'],similarity=sim,delta_chars=delta,text_sha256=sha256_text(text))

 @app.route('/api/v1/certificates/<cert_id>/export')
 def export(cert_id):
  r=get_certificate(cert_id,app.config['DB_PATH']);
  if not r: abort(404)
  out={'cert_id':cert_id,'status':r['status'],'created_at':r['created_at'],'privacy_mode':r['privacy_mode'],'text_sha256':r['text_sha256'],'total_score':r['total_score'],'verdict_code':r['verdict_code'],'breakdown':json.loads(r['breakdown_json']),'flags':json.loads(r['flags_json']),'metrics':json.loads(r['metrics_json']),'disclaimer':'Сертификат подтверждает процесс создания в редакторе и не является судебной экспертизой.'}
  if r['privacy_mode']!='hash_only':out['final_text']=r['final_text']
  resp=make_response(json.dumps(out,ensure_ascii=False,indent=2)); resp.headers['Content-Type']='application/json'; resp.headers['Content-Disposition']=f'attachment; filename={cert_id}_proof.json'; return resp
 return app
