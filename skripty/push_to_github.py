import os
import subprocess
from datetime import datetime

# TENTO KOD PUSHNE ZMENY DO GITHUB REPOZITARA
repo_path = r"CESTA KDE SA NACHADZA GIT REPOZITAR"

def main():
    os.chdir(repo_path)

    now = datetime.now()
    commit_msg = now.strftime("Script commit %d-%m_%H-%M")

    try:
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", commit_msg], check=True)
        subprocess.run(["git", "push", "origin", "main"], check=True)
        print("Zmeny boli pushnuté na GitHub.")
    except subprocess.CalledProcessError as e:
        print(f"Chyba pri vykonávaní Git príkazu: {e}")

    input("Stlač Enter pre ukončenie...")

if __name__ == "__main__":
    main()
