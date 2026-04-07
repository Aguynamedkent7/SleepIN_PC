#!/usr/bin/env python3
import re
import webbrowser
import subprocess
import time
from urllib.parse import urlparse, parse_qs, quote

# Regex excludes quotes and brackets so it cleanly rips the link out
URL_PATTERN = r"((?:https?:\/\/)?(?:[a-zA-Z0-9.-]+\.)?(?:zoom\.us|meet\.google\.com)\/[^\s'\"<>]+)"

# Your auto-fill name for Zoom
MY_NAME = "CS3B - Kent Vincent Butaya"

def launch_class(url):
    if not url.startswith("http"):
        url = "https://" + url
    
    print(f"\n🔗 Link intercepted: {url}")

    if "zoom.us" in url:
        id_match = re.search(r'/j/(\d+)', url)
        if id_match:
            meeting_id = id_match.group(1)
            
            parsed = urlparse(url)
            pwd = parse_qs(parsed.query).get('pwd', [''])[0]
            
            encoded_name = quote(MY_NAME)
            zoommtg = f"zoommtg://zoom.us/join?action=join&confno={meeting_id}&uname={encoded_name}"
            
            if pwd:
                zoommtg += f"&pwd={pwd}"
                
            print(f"⚡ Bypassing browser, opening Zoom native app directly...")
            subprocess.Popen(['xdg-open', zoommtg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # --- NEW AUTO-JOIN KEYSTROKE SEQUENCE ---
            print("⏳ Waiting 5 seconds for Zoom to load...")
            time.sleep(10) 
            
            print("⌨️  Executing keypress sequence...")
            
            # 1. Tab once, Enter once (Turn off mic/video)
            subprocess.run(['wtype', '-k', 'Tab'])
            time.sleep(0.3)
            subprocess.run(['wtype', '-k', 'Return'])
            time.sleep(0.3)
            
            # 2. Tab 7 times to reach the Join button
            for _ in range(7):
                subprocess.run(['wtype', '-k', 'Tab'])
                time.sleep(0.1) # Tiny delay to prevent dropped inputs
            
            # 3. Final Enter to join the call
            subprocess.run(['wtype', '-k', 'Return'])
            
            print("✅ Successfully joined!")
            return

    # Google Meet fallback
    print(f"🌐 Opening in web browser...")
    webbrowser.open(url)

def start_spy_service():
    print("AutoClass Spy Connected! Eavesdropping on notifications...")
    
    process = subprocess.Popen(
        ['dbus-monitor', "interface='org.freedesktop.Notifications',member='Notify'"],
        stdout=subprocess.PIPE,
        text=True,
        bufsize=1 
    )
    
    try:
        for line in iter(process.stdout.readline, ''):
            if not line:
                break
                
            if "string" in line or "member=" in line:
                print(line.strip())
            
            matches = re.findall(URL_PATTERN, line, re.IGNORECASE)
            if matches:
                found_link = matches[0]
                launch_class(found_link)
                
    except KeyboardInterrupt:
        print("\n❌ Auto-Join Cancelled")
        process.terminate()

if __name__ == '__main__':
    start_spy_service()