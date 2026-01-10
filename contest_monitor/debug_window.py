import time
import subprocess
from AppKit import NSWorkspace

def get_active_app_pyobjc():
    workspace = NSWorkspace.sharedWorkspace()
    active_app = workspace.frontmostApplication()
    if active_app:
        return active_app.localizedName(), active_app.processIdentifier()
    return None, None

def get_active_app_applescript():
    script = 'tell application "System Events" to get name of first application process whose frontmost is true'
    try:
        result = subprocess.check_output(['osascript', '-e', script], text=True).strip()
        return result
    except Exception as e:
        return f"Error: {e}"

print("Monitoring active window... Press Ctrl+C to stop.")
print(f"{ 'PyObjC Name':<20} | { 'AppleScript Name':<20}")
print("-" * 45)

try:
    while True:
        py_name, _ = get_active_app_pyobjc()
        as_name = get_active_app_applescript()
        
        print(f"{str(py_name):<20} | {str(as_name):<20}")
        time.sleep(1)
except KeyboardInterrupt:
    print("\nStopped.")
