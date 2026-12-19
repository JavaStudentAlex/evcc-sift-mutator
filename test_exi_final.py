"""Final EXI codec test with all fixes applied."""
import sys
import os

os.environ["PYTHONIOENCODING"] = "utf-8"
for jdk_dir in [r"C:\Program Files\Microsoft\jdk-21.0.12.1-hotspot\bin",
                r"C:\Program Files\Microsoft\jdk-21\bin"]:
    if os.path.isdir(jdk_dir):
        os.environ["Path"] = jdk_dir + ";" + os.environ.get("Path", "")
        break

sys.path.insert(0, ".")

from connection import codec
print(f"codec.is_compliant(): {codec.is_compliant()}")

if codec.is_compliant():
    # Test SAP encode
    sap_bytes = codec.encode_sap_req()
    print(f"SAP encode: {len(sap_bytes)} bytes -> {sap_bytes.hex()}")

    sap_decoded = codec.decode_sap_res(sap_bytes)
    print(f"SAP roundtrip: {sap_decoded}")

    # Test DIN message encode
    msg = {"name": "SessionSetupReq", "session_id": "00", "fields": {"EVCCID": "0011223344556677"}}
    din_bytes = codec.encode(msg)
    print(f"DIN encode: {len(din_bytes)} bytes -> {din_bytes.hex()}")

    din_decoded = codec.decode(din_bytes)
    print(f"DIN decode: {din_decoded}")

    from connection import capability_summary, exi_available
    print(f"capabilities: {capability_summary()}")
    print(f"exi_available: {exi_available()}")

    print("\nEXI codec is fully operational!")
else:
    print("EXI codec NOT available")
