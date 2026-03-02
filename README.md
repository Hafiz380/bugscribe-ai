# BugScribe AI 🔐
> AI-Powered Bug Bounty Report Generator

## Features
- AI-generated bug bounty reports (HackerOne, Bugcrowd, Generic formats)
- CVSS 3.1 score calculation with visual widget and metric breakdown
- Vulnerability classifier for quick triage
- PDF export with professional dark theme
- Auth with JWT (register/login/me)
- Report history, stats, caching, and daily limits for free plan
- Demo Mode (no API key needed)
- Burp Suite extension for one-click report generation from requests
- Docker support; unified setup and run scripts

## Quick Start
1. Clone repo
2. Copy env and set keys
   ```bash
   cp .env.example .env
   # Optional: set ANTHROPIC_API_KEY=demo for demo mode
   ```
3. Make scripts executable (Linux/macOS):
   ```bash
   chmod +x setup.sh run.sh
   ```
4. Setup:
   ```bash
   ./setup.sh
   ```
   If .env.example is missing, setup creates a demo .env automatically.
5. Run:
   ```bash
   ./run.sh
   ```
6. Open http://localhost:5173

## Demo Mode (No API Key Required)
- Set `ANTHROPIC_API_KEY=demo` in `.env` to enable built-in demo report generation.
- Generates a realistic Stored XSS report for demo-shop.com.

## Burp Suite Extension Setup
1. Burp → Extender → Extensions → Add
2. Type: Python (Jython)
3. Select file: `burp-extension/BugScribeExtension.py`
4. Create `~/.bugscribe_token` with your JWT token (from the app)
5. Right-click requests → “Send to BugScribe AI Report Generator”

## API Documentation
- Swagger UI: http://localhost:8000/docs
- Endpoints:
  - POST /api/auth/register
  - POST /api/auth/login
  - GET /api/auth/me
  - POST /api/reports/generate
  - GET /api/reports/
  - GET /api/reports/{id}
  - POST /api/reports/{id}/export/pdf
  - DELETE /api/reports/{id}
  - GET /api/stats
  - GET /health

## Supported Vulnerability Types
- SQL Injection, XSS (Stored/Reflected/DOM), SSRF, IDOR, RCE, CSRF, XXE, Open Redirect, Auth Bypass, Path Traversal, LFI, RFI, Business Logic, Information Disclosure, Broken Access Control

## Tech Stack
- Backend: FastAPI, SQLAlchemy, Pydantic, ReportLab
- Frontend: React, Vite, TailwindCSS
- AI: Anthropic/OpenAI (with Demo Mode)

## Monetization Ideas
- Pro plan with unlimited generations
+- Team workspaces and collaboration
+- Private on-prem deployment support
+- Template marketplace and advanced analytics

## License
MIT
