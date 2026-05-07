# Virtual Environment Setup Guide

## What is This?

Your evidence management system now runs in an **isolated Python virtual environment** (`venv`). This keeps the system clean and separate from your system Python installation.

---

## How to Activate the Virtual Environment

### Once (First Time Setup - Already Done! ✅)
```powershell
python -m venv venv
```

### Every Time You Start a New PowerShell Session

1. **Open PowerShell** in the project folder
2. **Run this command:**

```powershell
.\venv\Scripts\Activate.ps1
```

3. You should see **(venv)** prefix in your terminal:
```
(venv) PS C:\Users\hp\CascadeProjects\Block chain Evideneces>
```

---

## How to Exit the Virtual Environment

Simply type:
```powershell
deactivate
```

---

## Virtual Environment Folder Structure

```
Block Chain Evideneces/
├── venv/                    # Virtual environment (1000+ files, safe to ignore)
│   ├── Scripts/             # Python executables and activation scripts
│   ├── Lib/                 # Installed packages (Flask, Werkzeug, Jinja2, etc.)
│   └── pyvenv.cfg           # Configuration
├── data/                    # Blockchain data
│   ├── chain.json           # Evidence ledger
│   ├── evidence_files/      # Stored evidence
├── blockchain.py            # Core blockchain
├── verify.py                # CLI tool
├── app.py                   # Flask web UI
├── requirements.txt         # Package list
└── README.md                # Main documentation
```

---

## Installed Packages in This Virtual Environment

```
Flask 3.1.2              # Web framework
Werkzeug 3.1.5          # HTTP utilities
Jinja2 3.1.6            # Template engine
MarkupSafe 3.0.3        # Safe HTML rendering
click 8.3.1             # CLI utilities
itsdangerous 2.2.0      # Data signing
blinker 1.9.0           # Signal dispatcher
```

**Plus Python Standard Library** (hashlib, json, datetime, shutil, argparse, etc.)

---

## Quick Commands (With venv Activated)

### Initialize:
```powershell
python verify.py init
```

### Add Evidence:
```powershell
python verify.py add --file "path\to\evidence.jpg" --case "CASE-001" --officer "Name" --desc "Description"
```

### Verify Chain:
```powershell
python verify.py verify
```

### List Evidence:
```powershell
python verify.py list
```

### Start Web UI:
```powershell
python app.py
# Then open http://127.0.0.1:5000
```

---

## To Install Additional Packages Later

With venv activated:
```powershell
pip install package_name
```

Example:
```powershell
pip install requests
```

---

## Why Use a Virtual Environment?

✅ **Isolation** — Flask and dependencies don't affect your system Python  
✅ **Clean** — Easy to delete the entire `venv/` folder if needed  
✅ **Reproducible** — Same versions across machines (update `requirements.txt`)  
✅ **Professional** — Industry standard practice for Python projects  

---

## If Something Goes Wrong

### "scripts are disabled" error?
Run once per session:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process -Force
```

### Delete and recreate venv?
```powershell
# Deactivate first
deactivate

# Remove venv folder
Remove-Item -Recurse venv

# Recreate it
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Check which Python is active?
```powershell
python --version
where.exe python
```

Should show: `C:\Users\hp\CascadeProjects\Block chain Evideneces\venv\Scripts\python.exe`

---

## Next Steps

1. ✅ Virtual environment created
2. ✅ Flask installed
3. Next: Run `python app.py` to start the web UI or use CLI commands

**Questions?** Check README.md for detailed usage instructions.
