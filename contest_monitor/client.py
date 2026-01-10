import argparse
import requests
import time
import sys
import os
import json
import platform
import subprocess
import psutil

# Configuration
SERVER_URL = "http://10.169.145.13:8000"
CONFIG_FILE = ".contest_config"

def get_active_window_macos():
    # Use AppleScript to get the frontmost app and its main window title
    # This requires 'Accessibility' permissions (System Preferences -> Security & Privacy -> Privacy -> Accessibility)
    # but is generally more robust than Quartz for simple active window detection if Screen Recording perm is missing.
    script = '''
    tell application "System Events"
        set frontApp to first application process whose frontmost is true
        set appName to name of frontApp
        set windowTitle to ""
        try
            set windowTitle to name of window 1 of frontApp
        end try
        return appName & ":::" & windowTitle
    end tell
    '''
    
    try:
        result = subprocess.check_output(['osascript', '-e', script], text=True).strip()
        if ":::" in result:
            app_name, window_title = result.split(":::", 1)
            return app_name, window_title
        else:
            return result, "Unknown"
    except subprocess.CalledProcessError as e:
        # Fallback or error logging
        return "Error", str(e)
    except Exception:
        return "Unknown", "Unknown"

def get_active_window_windows():
    try:
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return "Unknown", "Unknown"

        # Get Window Title
        length = user32.GetWindowTextLengthW(hwnd)
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buff, length + 1)
        window_title = buff.value

        # Get Process ID to get App Name
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        
        try:
            app_name = psutil.Process(pid.value).name()
        except psutil.NoSuchProcess:
            app_name = "Unknown Process"
            
        return app_name, window_title
    except Exception:
        return "Windows Error", "Unknown"

def get_active_window_linux():
    # Requires 'xprop' to be installed
    try:
        root = subprocess.check_output(['xprop', '-root', '_NET_ACTIVE_WINDOW'], text=True)
        window_id = root.split()[-1]
        
        if window_id == "0x0":
            return "Desktop", "Desktop"
        
        # Get Window Title
        title_output = subprocess.check_output(['xprop', '-id', window_id, '_NET_WM_NAME'], text=True)
        window_title = title_output.split('=', 1)[-1].strip().strip('"')
        
        # Get PID for App Name
        pid_output = subprocess.check_output(['xprop', '-id', window_id, '_NET_WM_PID'], text=True)
        pid = int(pid_output.split('=', 1)[-1].strip())
        
        try:
            app_name = psutil.Process(pid).name()
        except psutil.NoSuchProcess:
            app_name = "Unknown"
            
        return app_name, window_title
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return "Linux (xprop missing?)", "Unknown"

def register_user(server_url):
    print("--- Contest Registration ---")
    full_name = input("Full Name: ").strip()
    roll_no = input("AU Roll No: ").strip()
    clan_name = input("Clan Name: ").strip()
    team_leader = input("Team Leader Name: ").strip()

    data = {
        "full_name": full_name,
        "roll_no": roll_no,
        "clan_name": clan_name,
        "team_leader": team_leader
    }

    try:
        response = requests.post(f"{server_url}/register", json=data)
        response.raise_for_status()
        res_json = response.json()
        user_id = res_json['id']
        print(f"✅ Registration successful! (ID: {user_id})")
        
        # Save to config
        with open(CONFIG_FILE, 'w') as f:
            json.dump({"user_id": user_id, "server_url": server_url}, f)
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Registration failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"Server response: {e.response.text}")
        sys.exit(1)

def start_monitoring():
    if not os.path.exists(CONFIG_FILE):
        print("❌ Not registered. Please run with --register first.")
        sys.exit(1)
    
    with open(CONFIG_FILE, 'r') as f:
        config = json.load(f)
    
    user_id = config['user_id']
    server_url = config.get('server_url', SERVER_URL)

    print(f"--- Monitoring Started for User ID: {user_id} ---")
    print("Keep this script running during the contest.")
    print("Press Ctrl+C to stop.")

    last_app = None
    last_title = None

    try:
        while True:
            system = platform.system()
            if system == 'Darwin':
                app_name, window_title = get_active_window_macos()
            elif system == 'Windows':
                app_name, window_title = get_active_window_windows()
            elif system == 'Linux':
                app_name, window_title = get_active_window_linux()
            else:
                app_name, window_title = "Unsupported OS", "Unknown"

            if app_name is None: # Library missing
                sys.exit(1)

            # Check for change
            if app_name != last_app or window_title != last_title:
                # Log it
                try:
                    requests.post(f"{server_url}/log", json={
                        "participant_id": user_id,
                        "application": app_name,
                        "window_title": window_title
                    }, timeout=2) # Short timeout to not block
                except requests.exceptions.RequestException as e:
                    # Only print errors, not successful logs
                    pass
                
                last_app = app_name
                last_title = window_title
            
            time.sleep(1) # Check every second

    except KeyboardInterrupt:
        print("\n--- Monitoring Stopped ---")

def main():
    parser = argparse.ArgumentParser(description="Contest Tab Switch Detector")
    parser.add_argument('--register', action='store_true', help='Register for the contest')
    parser.add_argument('--start', action='store_true', help='Start monitoring')
    parser.add_argument('--stop', action='store_true', help='Stop monitoring (Ctrl+C also works)')
    parser.add_argument('--url', type=str, default=SERVER_URL, help=f'Server URL (default: {SERVER_URL})')

    args = parser.parse_args()

    if args.register:
        register_user(args.url)
    elif args.start:
        start_monitoring()
    elif args.stop:
        print("To stop monitoring, simply press Ctrl+C in the window where --start is running.")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
