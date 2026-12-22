import hashlib,hmac,json,re

def normalize_text(text): return re.sub(r'[ \t]+$','', (text or '').replace('\r\n','\n').replace('\r','\n'), flags=re.M)

def sha256_text(text): return hashlib.sha256(normalize_text(text).encode()).hexdigest()
