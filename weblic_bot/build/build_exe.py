"""
Script para criar executável do WebLic Bot usando cx_Freeze
"""

import sys
import os
from cx_Freeze import setup, Executable

# Adiciona o diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configurações base
build_exe_options = {
    "packages": [
        "playwright", "tkinter", "asyncio", "threading", 
        "datetime", "logging", "dataclasses", "typing",
        "playsound", "ntplib", "requests", "beautifulsoup4"
    ],
    "excludes": [
        "test", "unittest", "pdb", "pydev", "tkinter.test"
    ],
    "include_files": [
        ("assets/", "assets/"),
        ("config/", "config/")
    ],
    "include_msvcrt": True,
    "build_exe": "dist"
}

# Configurações do executável
base = None
if sys.platform == "win32":
    base = "Win32GUI"  # Remove console window

# Executável principal
executable = Executable(
    script="../main.py",
    base=base,
    target_name="WebLicBot.exe",
    icon="../assets/icon.ico" if os.path.exists("../assets/icon.ico") else None
)

# Setup
setup(
    name="WebLic Bot",
    version="1.0.0",
    description="Sistema automatizado de lances para WebLic",
    author="Seu Nome",
    options={"build_exe": build_exe_options},
    executables=[executable]
)