import hashlib,hmac,json,re

def normalize_text(text): return re.sub(r'[ \t]+$','', (text or '').replace('\r\n','\n').replace('\r','\n'), flags=re.M)

def sha256_text(text): return hashlib.sha256(normalize_text(text).encode()).hexdigest()

def canonical_json(obj): return json.dumps(obj or {},ensure_ascii=False,sort_keys=True,separators=(',',':'))
