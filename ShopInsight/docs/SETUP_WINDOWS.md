# Phase 1 – Windows 11 setup (all free)
1. **Python 3.11+**: https://www.python.org/downloads/ – tick **"Add python.exe to PATH"**. Verify: `python --version`
2. **Node.js LTS**: https://nodejs.org/ → `node --version`, `npm --version`
3. **VS Code**: https://code.visualstudio.com/
4. **Git**: https://git-scm.com/downloads → `git --version`
5. **Power BI Desktop**: Microsoft Store or https://www.microsoft.com/en-us/power-platform/products/power-bi/desktop (Windows only, free)
6. **Postman** (optional): https://www.postman.com/downloads/
7. **VS Code extensions**: Python, Pylance, SQLite Viewer (or SQLite), ES7+ React snippets, ESLint, Prettier, GitLens, Rainbow CSV.
   Or in a terminal: `code --install-extension ms-python.python` etc.
8. **Project folder:** unzip ShopInsight.zip to `D:\ShopInsight`, then `cd D:\ShopInsight` and `code .`
9. **Virtual environment** (VS Code terminal → Command Prompt):
```bat
python -m venv venv
venv\Scripts\activate
pip install -r backend\requirements.txt
```
PowerShell error "running scripts is disabled"? Run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use Command Prompt.
10. **Verify:** `python --version`, `node --version`, `git --version`, `pip list` (flask, pandas present).

## Folders
backend=API · frontend=React app · data/raw|processed|exports=CSV stages and Excel · scripts=Python pipeline · sql=schema & queries · powerbi=Power BI work · reports=charts/CSVs · screenshots=README images · docs=documentation.

## Run (two terminals)
Terminal 1: `venv\Scripts\activate` → `python scripts\run_pipeline.py` (once) → `python backend\app.py`
Terminal 2: `cd frontend` → `npm install` → `npm run dev` → open http://localhost:5173

## Troubleshooting
- `python` not found → reinstall with PATH ticked, or use `py`.
- `pip install` fails → `python -m pip install --upgrade pip`, retry.
- Port 5000 busy (rare on Windows) → change `port` in backend/app.py **and** `VITE_API_URL` in frontend/.env.
- Dashboard shows "Cannot reach the server" → backend not running.
- Login loops / 401 → open the site as `http://localhost:5173` (not 127.0.0.1) so the cookie origin matches CORS.
- `no such table` → run `python scripts\run_pipeline.py` first.
