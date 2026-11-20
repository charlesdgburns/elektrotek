import asyncio
import glob
import os
import sqlite3
import pandas as pd
from victron_trends import SERIES, finest, pull_samples
from victron_trends.ble import pull_device

# --- CONFIGURATION PATHS ---
APPDATA_DIR = os.path.expanduser(r"~\AppData\Local\Victron Energy\Victron Connect")
OUTPUT_DIR = r"C:\Users\owner\Coding\elektrotek\solceller\data"
OUTPUT_FILENAME = "solar_trends_history.csv"

def find_mac_from_cache(appdata_path):
    """Scans the local VictronConnect SQLite cache to find the MPPT Bluetooth MAC address."""
    print(f"[*] Searching for VictronConnect cache in: {appdata_path}")
    db_files = glob.glob(os.path.join(appdata_path, "*.sqlite"))
    
    if not db_files:
        print("[!] No SQLite cache files found in the specified AppData path.")
        return None

    db_path = max(db_files, key=os.path.getmtime)
    print(f"[*] Found cache database: {db_path}")
    
    mac_address = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        
        if "macAddresses" in tables:
            cursor.execute("SELECT * FROM macAddresses;")
            rows = cursor.fetchall()
            for row in rows:
                for item in row:
                    if isinstance(item, str) and len(item.replace(":", "").replace("-", "")) == 12:
                        mac_address = item
                        break
                if mac_address:
                    break
        conn.close()
    except Exception as e:
        print(f"[!] Error reading SQLite database: {e}")
        
    return mac_address

async def pull_and_save_trends(mac_address):
    """Attempts pulling trends from the device using multiple MAC formatting variants."""
    clean_hex = mac_address.replace(":", "").replace("-", "").lower()
    variants = [
        mac_address,
        ":".join(clean_hex[i:i+2] for i in range(0, 12, 2)).upper(),
        ":".join(clean_hex[i:i+2] for i in range(0, 12, 2)).lower(),
        clean_hex
    ]
    variants = list(dict.fromkeys(variants))
    
    result = None
    for variant in variants:
        print(f"[*] Trying to pull trends using MAC variant: {variant}...")
        try:
            result = await pull_device(variant, attempts=3)
            if result and "series_map" in result:
                print(f"[+] Successfully connected using MAC: {variant}")
                break
        except Exception as e:
            print(f"[!] Attempt with {variant} failed: {e}")
            
    if not result or "series_map" not in result:
        print("[!] Failed to connect and pull trends with all MAC variants.")
        return pd.DataFrame()
        
    print("[*] Processing flash memory blocks into time-series records...")
    samples = pull_samples(result)
    all_records = []
    
    for index, reg in enumerate(result["series_map"]):
        name, unit, divisor = SERIES.get(reg, (hex(reg), "", 1))
        history = finest(samples, index)
        
        if history:
            for item in history:
                if hasattr(item, "time") and hasattr(item, "value"):
                    all_records.append({
                        "unix_time": item.time,
                        "metric": name,
                        "value": item.value / divisor,
                        "unit": unit
                    })
                    
    df_raw = pd.DataFrame(all_records)
    if df_raw.empty:
        print("[!] No history sample records found.")
        return pd.DataFrame()
        
    df_raw["timestamp"] = pd.to_datetime(df_raw["unix_time"], unit="s")
    df_pivot = df_raw.pivot_table(
        index=["timestamp", "unix_time"], 
        columns="metric", 
        values="value"
    ).reset_index()
    
    df_pivot.columns.name = None
    df_pivot = df_pivot.sort_values("timestamp").reset_index(drop=True)
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_filepath = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
    
    df_pivot.to_csv(output_filepath, index=False)
    print(f"[+] Successfully exported {len(df_pivot)} rows to formatted CSV: {output_filepath}")
    return df_pivot

async def main():
    mac = find_mac_from_cache(APPDATA_DIR)
    if not mac:
        print("[!] Could not auto-discover MAC address from cache. Falling back to default known MAC.")
        mac = "D0:44:5E:5A:2B:EC"
    else:
        print(f"[+] Discovered MAC address from local cache: {mac}")
        
    df = await pull_and_save_trends(mac)
    if not df.empty:
        print(df.head(10))

if __name__ == "__main__":
    # Standard terminal entrypoint using asyncio.run()
    asyncio.run(main())