import subprocess
import time
import sys
import os
import signal

def run_backend():
    print("🚀 Starting Backend (FastAPI)...")
    return subprocess.Popen(
        ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )

def run_frontend():
    print("🌐 Starting Frontend (HTTP Server)...")
    # Using python's built-in http.server to serve the frontend folder
    return subprocess.Popen(
        ["python3", "-m", "http.server", "3000", "--directory", "frontend"],
        stdout=sys.stdout,
        stderr=sys.stderr
    )

def main():
    backend_proc = None
    frontend_proc = None
    
    try:
        # Check if requirements are installed (optional, but good practice)
        # subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
        
        backend_proc = run_backend()
        frontend_proc = run_frontend()
        
        print("\n✅ Both servers are running!")
        print("📍 Frontend: http://localhost:3000")
        print("📍 Backend: http://localhost:8000")
        print("\nPress Ctrl+C to stop both servers.\n")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping servers...")
    finally:
        if backend_proc:
            backend_proc.terminate()
        if frontend_proc:
            frontend_proc.terminate()
        print("👋 Done.")

if __name__ == "__main__":
    main()
