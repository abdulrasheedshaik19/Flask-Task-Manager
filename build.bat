@echo off
setlocal
cd /d "%~dp0"

if not exist venv\Scripts\python.exe (
    python -m venv venv || goto :fail
)

venv\Scripts\python.exe -m pip install -r requirements.txt || goto :fail

if not exist dist mkdir dist

venv\Scripts\python.exe -c "import zipfile, pathlib; files = ['app.py','forms.py','models.py','routes.py','init_db.py','migrate_db.py','requirements.txt','README.md','LICENSE']; z = zipfile.ZipFile('dist/flask-task-manager-v1.zip', 'w', zipfile.ZIP_DEFLATED); [z.write(f, 'flask-task-manager/' + f) for f in files]; [z.write(t, 'flask-task-manager/templates/' + t.name) for t in sorted(pathlib.Path('templates').glob('*.html'))]; z.close()" || goto :fail

echo Built dist\flask-task-manager-v1.zip
exit /b 0

:fail
echo Build failed.
exit /b 1
