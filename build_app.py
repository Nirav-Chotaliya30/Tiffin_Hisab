import os
import sys
import subprocess
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_step(command, step_name):
    print(f"\n==========================================")
    print(f"[STEP] {step_name}")
    print(f"Command: {command}")
    print(f"==========================================")
    result = subprocess.run(command, shell=True, cwd=BASE_DIR)
    if result.returncode != 0:
        print(f"[FAILED] Step: {step_name} with return code {result.returncode}")
        sys.exit(result.returncode)
    print(f"[SUCCESS] Completed: {step_name}")

def main():
    print("--------------------------------------------------")
    print("Building Tiffin Hisab Windows Desktop Application")
    print("--------------------------------------------------")

    # 1. Generate Icons
    icon_script = os.path.join(BASE_DIR, "assets", "generate_icons.py")
    run_step(f'"{sys.executable}" "{icon_script}"', "Generate App Icons")

    # 2. Run PyInstaller Build
    spec_file = os.path.join(BASE_DIR, "TiffinHisab.spec")
    run_step(f'"{sys.executable}" -m PyInstaller --noconfirm "{spec_file}"', "Package Executable with PyInstaller")

    exe_path = os.path.join(BASE_DIR, "dist", "TiffinHisab", "TiffinHisab.exe")
    if os.path.exists(exe_path):
        print(f"\n[OK] Standalone Windows Executable built at:\n{exe_path}")
    else:
        print("\n[ERROR] Executable was not found!")
        sys.exit(1)

    # 3. Check for Inno Setup Compiler (iscc)
    iscc_paths = [
        "iscc",
        r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
        r"C:\Program Files\Inno Setup 6\ISCC.exe"
    ]

    iscc_found = None
    for p in iscc_paths:
        if shutil.which(p) or os.path.exists(p):
            iscc_found = p
            break

    if iscc_found:
        iss_file = os.path.join(BASE_DIR, "installer", "installer.iss")
        run_step(f"\"{iscc_found}\" \"{iss_file}\"", "Compile Windows Setup Installer")
        setup_exe = os.path.join(BASE_DIR, "installer_output", "TiffinHisabSetup.exe")
        if os.path.exists(setup_exe):
            print(f"\n[SUCCESS] Final Windows Installer created at:\n{setup_exe}")
    else:
        print("\n[INFO] Inno Setup compiler (ISCC.exe) not detected on system PATH.")
        print("       The PyInstaller standalone build is ready in `dist/TiffinHisab/`.")
        print("       To build `TiffinHisabSetup.exe`, install Inno Setup 6 and run `iscc installer/installer.iss`.")

if __name__ == "__main__":
    main()

