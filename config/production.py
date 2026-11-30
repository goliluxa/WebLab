"""Production settings for Dokploy; local settings remain unchanged."""
from .settings import *

DATABASES['default']['NAME'] = BASE_DIR / 'data' / 'db.sqlite3'
DATABASES['default']['OPTIONS'] = {'timeout': 20}
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
