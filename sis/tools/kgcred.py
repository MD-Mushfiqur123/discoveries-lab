import json, os
tok = open('/tmp/kgtoken').read().strip()
cred = {"username": "mdmusfiqurrahim", "key": tok}
path = os.path.expanduser('~/.config/kaggle/kaggle.json')
with open(path, 'w') as f:
    json.dump(cred, f)
os.chmod(path, 0o600)
print("creds written to", path)
