import hashlib,hmac,json,re

def normalize_text(text): return re.sub(r'[ \t]+$','', (text or '').replace('\r\n','\n').replace('\r','\n'), flags=re.M)

def sha256_text(text): return hashlib.sha256(normalize_text(text).encode()).hexdigest()

def canonical_json(obj): return json.dumps(obj or {},ensure_ascii=False,sort_keys=True,separators=(',',':'))

def telemetry_hash(t): return hashlib.sha256(canonical_json(t).encode()).hexdigest()

def sign(key,cert_id,created,text_hash,t_hash,total): return hmac.new(key,f'{cert_id}|{created}|{text_hash}|{t_hash}|{total}'.encode(),hashlib.sha256).hexdigest()

def verify_signature(key,row): return hmac.compare_digest(sign(key,row['cert_id'],row['created_at'],row['text_sha256'],row['telemetry_sha256'],row['total_score']),row['signature'])

def similarity(a,b):
 a=normalize_text(a); b=normalize_text(b)
 if a==b:return 100.0,0
 import difflib
 return round(difflib.SequenceMatcher(None,a,b).ratio()*100,2),abs(len(a)-len(b))
