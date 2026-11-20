import asyncio
from datetime import datetime
import pandas as pd
from bleak import BleakScanner
from victron_ble.devices import detect_device_type

# Replace with your actual MAC address and key from Step 1 (or hardcode them here)
MAC_ADDRESS = "AA:BB:CC:DD:EE:FF"  # <--- Put your MPPT MAC here
ENCRYPTION_KEY = (  # <--- Put your hex key string or bytes here
    "1234567890abcdef1234567890abcdef"
)

data_log = []


def detection_callback(device, advertisement_data):
  # Check if the advertisement packet contains Victron manufacturer data
  manufacturer_data = advertisement_data.manufacturer_data
  if 771 in manufacturer_data:  # Victron manufacturer ID
    raw_data = manufacturer_data[771]
    try:
      # Detect device model and parse packet using the key
      parser = detect_device_type(raw_data)
      if parser:
        device_parser = parser(encryption_key=bytes.fromhex(ENCRYPTION_KEY))
        parsed_vals = device_parser.parse(raw_data)

        timestamp = datetime.now()
        row = {
            "timestamp": timestamp,
            "voltage": getattr(parsed_vals, "get_voltage", lambda: None)(),
            "current": getattr(parsed_vals, "get_current", lambda: None)(),
            "power": getattr(parsed_vals, "get_power", lambda: None)(),
        }

        data_log.append(row)
        print(
            f"[{timestamp.strftime('%H:%M:%S')}] Power:"
            f" {row['power']}W | Voltage: {row['voltage']}V"
        )
    except Exception:
      # Ignore malformed or un-decrypted packets from other nearby Victron devices
      pass


async def main():
  scanner = BleakScanner(detection_callback=detection_callback)
  print(f"[*] Listening to BLE broadcasts for device {MAC_ADDRESS}...")
  print("[*] Press Ctrl+C to stop and save CSV.")

  await scanner.start()
  try:
    while True:
      await asyncio.sleep(1.0)
  except asyncio.CancelledError:
    pass
  finally:
    await scanner.stop()

    # Export to Pandas DataFrame and CSV
    if data_log:
      df = pd.DataFrame(data_log)
      df.to_csv("victron_ble_log.csv", index=False)
      print(f"[*] Saved {len(df)} records to victron_ble_log.csv")
      print(df.head())
    else:
      print("[!] No packets captured.")


if __name__ == "__main__":
  try:
    asyncio.run(main())
  except KeyboardInterrupt:
    print("\n[*] Log saved successfully.")