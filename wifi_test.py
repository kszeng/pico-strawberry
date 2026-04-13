import network
import time
import machine
import rp2

def run_diagnostics(ssid, password):
    print("--- Pico W WiFi Diagnostics ---")
    
    # 1. Hardware Check
    try:
        wlan = network.WLAN(network.STA_IF)
        wlan.active(False)
        time.sleep(1)
        wlan.active(True)
        print("[OK] WiFi Chip initialized successfully.")
    except Exception as e:
        print(f"[FAIL] Chip Error: {e}")
        print("Suggestion: This is a Hardware/Voltage issue. Try a different cable.")
        return

    # 2. Power Config
    print("Setting High-Performance Power Mode...")
    wlan.config(pm=0xa11140) 
    
    # 3. Environment Scan
    print(f"Scanning for '{ssid}'...")
    networks = wlan.scan()
    found = False
    for n in networks:
        if n[0].decode('utf-8') == ssid:
            found = True
            rssi = n[3]
            print(f"[OK] Found SSID! Signal Strength (RSSI): {rssi} dBm")
            if rssi < -80:
                print("Warning: Signal is very weak. Move closer to router.")
            break
    
    if not found:
        print(f"[FAIL] SSID '{ssid}' not found in scan.")
        print("Available networks:", [n[0].decode('utf-8') for n in networks])
        return

    # 4. Connection Attempt
    print(f"Attempting connection to {ssid}...")
    wlan.connect(ssid, password)
    
    # Monitor status codes
    max_wait = 20
    while max_wait > 0:
        status = wlan.status()
        # Status codes: 0=Link Down, 1=Join, 2=No IP, 3=Connected, -1=Fail
        if status == 3:
            print(f"[SUCCESS] Connected! IP Address: {wlan.ifconfig()[0]}")
            return
        elif status < 0:
            print(f"[FAIL] Connection failed with status code: {status}")
            print("Suggestion: Check PSK/Password or Router Security (WPA3/PMF).")
            return
        
        print(f"Waiting... Status: {status}")
        time.sleep(1)
        max_wait -= 1

    if wlan.status() != 3:
        print("[FAIL] Connection timed out after 20 seconds.")

# --- RUN TEST ---
# Replace with your actual credentials
SSID = r'Kit'
PASSWORD = 'uivrfpg47ik31'

run_diagnostics(SSID, PASSWORD)