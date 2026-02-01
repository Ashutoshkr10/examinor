import sys
import os
import importlib

print(f"Python Executable: {sys.executable}")
print(f"CWD: {os.getcwd()}")

# Check Environment Variables (load .env manually to be sure)
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("dotenv loaded.")
except ImportError:
    print("python-dotenv not installed.")

print(f"GEMINI_API_KEY present: {'GEMINI_API_KEY' in os.environ}")
print(f"OPENAI_API_KEY present: {'OPENAI_API_KEY' in os.environ}")
print(f"DATABASE_URL present: {'DATABASE_URL' in os.environ}")

# Check Imports
modules = ['fastapi', 'sqlalchemy', 'uvicorn', 'pypdf', 'google.generativeai', 'faiss', 'pymysql']
for mod in modules:
    try:
        importlib.import_module(mod)
        print(f"[OK] {mod}")
    except ImportError as e:
        print(f"[FAIL] {mod}: {e}")

# Check Main Import
try:
    import main
    print("[OK] main module imported")
except Exception as e:
    print(f"[FAIL] main module import: {e}")
