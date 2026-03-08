"""
Script to clear Python bytecode cache files.
Run this if you encounter AttributeError issues.
"""
import os
import shutil
from pathlib import Path

def clear_pycache(root_dir: str = "."):
    """
    Clear all __pycache__ directories and .pyc files.
    
    Args:
        root_dir: Root directory to start clearing from
    """
    root_path = Path(root_dir)
    cleared_count = 0
    
    # Remove __pycache__ directories
    for pycache_dir in root_path.rglob("__pycache__"):
        try:
            shutil.rmtree(pycache_dir)
            print(f"✓ Removed: {pycache_dir}")
            cleared_count += 1
        except Exception as e:
            print(f"✗ Failed to remove {pycache_dir}: {e}")
    
    # Remove .pyc files
    for pyc_file in root_path.rglob("*.pyc"):
        try:
            pyc_file.unlink()
            print(f"✓ Removed: {pyc_file}")
            cleared_count += 1
        except Exception as e:
            print(f"✗ Failed to remove {pyc_file}: {e}")
    
    print(f"\n{'='*50}")
    print(f"Cache clearing complete! Removed {cleared_count} items.")
    print(f"{'='*50}")
    print("\nNext steps:")
    print("1. Restart your Streamlit application")
    print("2. Run: streamlit run defect_analysis_app/ui/app.py")

if __name__ == "__main__":
    print("Clearing Python bytecode cache...")
    print(f"{'='*50}\n")
    clear_pycache("defect_analysis_app")


