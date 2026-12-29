set -e
apt-get update -qq >/dev/null && apt-get install -y -qq libatomic1 >/dev/null 2>&1
# Versión fija: determina también la versión de Chromium que se descarga.
pip install -q --root-user-action=ignore playwright==1.66.1 2>/dev/null
python -m playwright install --with-deps chromium > /tmp/install.log 2>&1 || { tail -30 /tmp/install.log; exit 1; }
python /e2e/e2e.py
