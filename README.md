# TechServ

Django project for a service-center management system.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_SECRET_KEY='dev-secret-key'
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

On Windows PowerShell use:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = 'dev-secret-key'
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## PythonAnywhere deploy

1. Open a Bash console on PythonAnywhere.
2. Clone the repository:

```bash
git clone https://github.com/DanilShved/Techserv3.git ~/Techserv3
cd ~/Techserv3
```

3. Create a virtualenv with Python 3.13 and install dependencies:

```bash
mkvirtualenv --python=/usr/bin/python3.13 techserv3
pip install -r requirements.txt
```

4. Set environment variables in the Web tab or in the WSGI file:

```bash
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=change-this-secret-key
DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://yourusername.pythonanywhere.com
DJANGO_DATABASE_PATH=/home/yourusername/Techserv3/db.sqlite3
```

5. Run database and static-file setup:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

6. In the PythonAnywhere Web tab:

- Source code: `/home/yourusername/Techserv3`
- Working directory: `/home/yourusername/Techserv3`
- Virtualenv: `/home/yourusername/.virtualenvs/techserv3`
- Static files URL: `/static/`
- Static files directory: `/home/yourusername/Techserv3/staticfiles`
- WSGI file: copy the contents of `pythonanywhere_wsgi.py` and replace `yourusername`.

Then reload the web app.
