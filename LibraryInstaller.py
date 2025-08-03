# LibraryInstaller.py
# Created by Noah Hickman, Powertrain Integration Co-Op 2025

import subprocess
import sys

required_libraries = ['matplotlib', 'numpy', 'pandas', 'sv_ttk', 'py_pdf', 'fpdf']

def install_libraries(libraries):
    for library in libraries:
        try:
            print(f"Installing {library}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", library])
            print(f"{library} installed successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Failed to install {library}. Error: {e}")

install_libraries(required_libraries)