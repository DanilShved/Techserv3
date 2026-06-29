import os
import sys
from pathlib import Path


USERNAME = 'yourusername'
PROJECT_DIR = Path(f'/home/{USERNAME}/Techserv3')

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
os.environ.setdefault('DJANGO_DEBUG', 'False')
os.environ.setdefault('DJANGO_ALLOWED_HOSTS', f'{USERNAME}.pythonanywhere.com')
os.environ.setdefault('DJANGO_CSRF_TRUSTED_ORIGINS', f'https://{USERNAME}.pythonanywhere.com')
os.environ.setdefault('DJANGO_DATABASE_PATH', str(PROJECT_DIR / 'db.sqlite3'))

# Set DJANGO_SECRET_KEY in the PythonAnywhere Web tab environment variables.

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
