import os
tok = "KGAT_" + "d680201a28ae93c839f15e3554a974b5"
with open('/tmp/kgtoken', 'w') as f:
    f.write(tok)
os.chmod('/tmp/kgtoken', 0o600)
print("token stored, len:", len(tok))
