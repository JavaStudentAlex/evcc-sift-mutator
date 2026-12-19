"""Probe the IXXAT USB-to-CAN adapter and listen for CAN traffic.

This script:
1. Opens the IXXAT CAN interface at 500kbps (standard) and 1Mbps (analyzer)
2. Listens for any CAN frames for 10 seconds
3. Reports what it finds — frame IDs, data, message counts
"""
import sys
import os
import time

# Refresh PATH for newly installed Java
machine_path = os.environ.get("Path", "")
for jdk_dir in [r"C:\Program Files\Microsoft\jdk-21.0.12.1-hotspot\bin",
                r"C:\Program Files\Microsoft\jdk-21\bin"]:
    if os.path.isdir(jdk_dir) and jdk_dir not in machine_path:
        os.environ["Path"] = jdk_dir + ";" + machine_path
        machine_path = os.environ["Path"]

print("=" * 60)
print("  IXXAT CAN Bus Probe — Charger Analysis")
print("=" * 60)

import can

# Try both bitrates commonly used in EV charging
BITRATES = [500000, 1000000]
LISTEN_SECONDS = 10

for bitrate in BITRATES:
    print(f"\n--- Probing IXXAT channel 0 at {bitrate} bps ---")
    bus = None
    try:
        bus = can.Bus(interface="ixxat", channel=0, bitrate=bitrate)
        print(f"  Bus opened successfully at {bitrate} bps")
        
        frame_count = 0
        unique_ids = set()
        frames = []
        start = time.time()
        
        while time.time() - start < LISTEN_SECONDS:
            msg = bus.recv(timeout=1.0)
            if msg is not None:
                frame_count += 1
                unique_ids.add(hex(msg.arbitration_id))
                if frame_count <= 20:  # Log first 20 frames
                    frames.append(msg)
                    print(f"  [{frame_count:3d}] ID=0x{msg.arbitration_id:08X} "
                          f"DLC={msg.dlc} Data={msg.data.hex(' ')} "
                          f"{'EXT' if msg.is_extended_id else 'STD'} "
                          f"{'RTR' if msg.is_remote_frame else ''}")
        
        elapsed = time.time() - start
        print(f"\n  Results at {bitrate} bps ({elapsed:.1f}s):")
        print(f"    Total frames: {frame_count}")
        print(f"    Unique IDs:   {len(unique_ids)}")
        if unique_ids:
            print(f"    IDs seen:     {sorted(unique_ids)}")
            
            # Try to identify J1939 PGN from extended IDs
            j1939_pgns = set()
            for aid_hex in unique_ids:
                aid = int(aid_hex, 16)
                if aid > 0x7FF:  # Extended frame → likely J1939
                    pgn = (aid >> 8) & 0x3FFFF
                    j1939_pgns.add(f"0x{pgn:04X}")
            if j1939_pgns:
                print(f"    J1939 PGNs:   {sorted(j1939_pgns)}")
        
        if frame_count == 0:
            print("    No traffic detected — charger may be idle or not connected on CAN")
            
    except can.CanInitializationError as e:
        print(f"  Init error: {e}")
    except Exception as e:
        print(f"  Error: {type(e).__name__}: {e}")
    finally:
        if bus:
            try:
                bus.shutdown()
            except Exception:
                pass

# Also check connection capabilities with EXI
print("\n--- EXI Codec Check ---")
sys.path.insert(0, ".")
try:
    from connection import capability_summary, exi_available
    caps = capability_summary()
    print(f"  Capabilities: {caps}")
    print(f"  EXI available: {exi_available()}")
except Exception as e:
    print(f"  Error: {e}")

print("\nDone.")
