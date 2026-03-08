"""
Helper script to check and start Ollama service.
"""
import subprocess
import sys
import time
import httpx
import asyncio
from pathlib import Path


def check_ollama_installed() -> bool:
    """Check if Ollama is installed."""
    try:
        result = subprocess.run(
            ["ollama", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


async def check_ollama_running(base_url: str = "http://localhost:11434") -> bool:
    """Check if Ollama service is running."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{base_url}/api/tags")
            return response.status_code == 200
    except:
        return False


def get_ollama_models() -> list:
    """Get list of installed Ollama models."""
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]  # Skip header
            models = [line.split()[0] for line in lines if line.strip()]
            return models
        return []
    except:
        return []


def pull_model(model_name: str) -> bool:
    """Pull an Ollama model."""
    print(f"\n[PULL] Pulling model '{model_name}'...")
    print("This may take several minutes depending on the model size.\n")
    
    try:
        process = subprocess.Popen(
            ["ollama", "pull", model_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        if process.stdout:
            for line in process.stdout:
                print(line, end='')
        
        process.wait()
        return process.returncode == 0
    except Exception as e:
        print(f"[X] Error pulling model: {e}")
        return False


def start_ollama_serve():
    """Start Ollama serve in background."""
    print("\n[START] Starting Ollama service...")
    
    try:
        if sys.platform == "win32":
            # On Windows, Ollama typically runs as a service
            print("On Windows, Ollama should be running as a service.")
            print("If not, please start the Ollama application from the Start menu.")
        else:
            # On Unix-like systems, start ollama serve
            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print("[OK] Ollama service started in background")
            print("Waiting for service to be ready...")
            time.sleep(3)
    except Exception as e:
        print(f"[X] Error starting Ollama: {e}")


async def main():
    """Main function."""
    print("=" * 60)
    print("Ollama Setup Helper")
    print("=" * 60)
    
    # Check if Ollama is installed
    print("\n[1] Checking if Ollama is installed...")
    if not check_ollama_installed():
        print("[X] Ollama is not installed!")
        print("\n[!] Please install Ollama from: https://ollama.ai/download")
        print("\nAfter installation, run this script again.")
        return 1
    
    print("[OK] Ollama is installed")
    
    # Check if Ollama is running
    print("\n[2] Checking if Ollama service is running...")
    is_running = await check_ollama_running()
    
    if not is_running:
        print("[!] Ollama service is not running")
        
        response = input("\nWould you like to start Ollama? (y/n): ").lower()
        if response == 'y':
            start_ollama_serve()
            
            # Wait and check again
            print("\nVerifying service started...")
            await asyncio.sleep(2)
            is_running = await check_ollama_running()
            
            if not is_running:
                print("[X] Failed to start Ollama service")
                print("\nPlease start Ollama manually:")
                if sys.platform == "win32":
                    print("  - Open Ollama from the Start menu")
                else:
                    print("  - Run: ollama serve")
                return 1
    
    print("[OK] Ollama service is running")
    
    # Check for models
    print("\n[3] Checking installed models...")
    models = get_ollama_models()
    
    if not models:
        print("[!] No models installed")
    else:
        print(f"[OK] Found {len(models)} installed model(s):")
        for model in models:
            print(f"   - {model}")
    
    # Check for required model
    required_model = "llama2"
    print(f"\n[4] Checking for required model '{required_model}'...")
    
    if required_model not in models and not any(m.startswith(required_model) for m in models):
        print(f"[!] Model '{required_model}' is not installed")
        
        response = input(f"\nWould you like to pull '{required_model}'? (y/n): ").lower()
        if response == 'y':
            if pull_model(required_model):
                print(f"[OK] Successfully pulled '{required_model}'")
            else:
                print(f"[X] Failed to pull '{required_model}'")
                print(f"\nYou can manually pull it later with: ollama pull {required_model}")
        else:
            print(f"\nYou can pull it later with: ollama pull {required_model}")
    else:
        print(f"[OK] Model '{required_model}' is available")
    
    # Final status
    print("\n" + "=" * 60)
    print("[OK] Setup Complete!")
    print("=" * 60)
    print("\nYou can now run the defect analysis application:")
    print("  streamlit run defect_analysis_app/ui/app.py")
    print("\nOr start the MCP server:")
    print("  python -m defect_analysis_app.server.mcp_server")
    
    return 0


if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n[!] Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[X] Unexpected error: {e}")
        sys.exit(1)


