#!/bin/bash
set -e
echo "╔══════════════════════════════╗"
echo "║   BugScribe AI — Setup       ║"
echo "╚══════════════════════════════╝"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required"; exit 1
fi
PYV=$(python3 -c 'import sys; print("%d.%d" % (sys.version_info.major, sys.version_info.minor))')
MINOR=$(echo $PYV | cut -d. -f2)
if [ "$MINOR" -lt 8 ]; then
  echo "Python 3.8+ required"; exit 1
fi

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required"; exit 1
fi

if [ ! -f ".env" ]; then
  if [ -f ".env.example" ]; then
    cp .env.example .env
    echo ".env created from example"
  else
    cat > .env <<'EOF'
ANTHROPIC_API_KEY=demo
OPENAI_API_KEY=
SECRET_KEY=change_this_secret
DATABASE_URL=sqlite:///./bugscribe.db
AI_PROVIDER=anthropic
PORT=8000
EOF
    echo ".env created with demo defaults"
  fi
fi

python3 -m pip install -r requirements.txt
(cd frontend && npm install)

python3 - <<'PY'
from backend.database import Base, engine
Base.metadata.create_all(bind=engine)
print("Database initialized.")
PY

echo "Setup complete. Next:"
echo "1) ./run.sh"
echo "2) Open http://localhost:5173"
