import os
from pathlib import Path
from dotenv import load_dotenv

# Find project root (CreativeConnect)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / ".env")

CA_PATH = ROOT_DIR / os.getenv("CA_CERT_PATH", "ca.pem")

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", "4000")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "creative_connect"),
    "ssl_ca": str(CA_PATH),
    "ssl_verify_cert": True,
    "connection_timeout": 15,
}
print("DEBUG DB_HOST:", repr(os.getenv("DB_HOST")))
print("DEBUG DB_USER:", repr(os.getenv("DB_USER")))
_pw = os.getenv("DB_PASSWORD") or ""
print("DEBUG DB_PASSWORD length:", len(_pw), "first/last are space?", _pw[:1].isspace(), _pw[-1:].isspace())