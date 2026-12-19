"""Diagnose the EXI codec Pydantic compatibility issue on Windows."""
import sys
import os

os.environ["PYTHONIOENCODING"] = "utf-8"
for jdk_dir in [r"C:\Program Files\Microsoft\jdk-21.0.12.1-hotspot\bin",
                r"C:\Program Files\Microsoft\jdk-21\bin"]:
    if os.path.isdir(jdk_dir):
        os.environ["Path"] = jdk_dir + ";" + os.environ.get("Path", "")
        break

# First check what iso15118 version and pydantic version we have
import pydantic
print(f"pydantic: {pydantic.__version__}")

import iso15118
print(f"iso15118: {iso15118.__version__}")

# The error was: @root_validator with pre=False must specify skip_on_failure=True
# This is a pydantic v2 compatibility issue with iso15118's pydantic v1 models
# Let's check if we can monkeypatch it

# Try importing the codec directly
try:
    from connection import codec
    print(f"codec._available: {codec._available}")
    print(f"codec.is_compliant(): {codec.is_compliant()}")
except Exception as e:
    print(f"codec import error: {e}")

# If not available, let's try to understand the exact error
if not codec.is_compliant():
    print("\nDiagnosing EXI codec initialization...")
    try:
        from connection.codec import _patch_py4j_jar_lookup
        _patch_py4j_jar_lookup()
        
        from iso15118.shared.exi_codec import EXI
        from iso15118.shared.exificient_exi_codec import ExificientEXICodec
        from iso15118.shared.settings import load_shared_settings
        
        load_shared_settings()
        print("load_shared_settings() OK")
        
        exi = EXI()
        exi.set_exi_codec(ExificientEXICodec())
        print("EXI codec initialized successfully!")
        
        # Try a test encode
        from iso15118.shared.messages.app_protocol import AppProtocol, SupportedAppProtocolReq
        from iso15118.shared.messages.enums import Namespace
        
        req = SupportedAppProtocolReq(
            AppProtocol=[
                AppProtocol(
                    ProtocolNamespace="urn:din:70121:2012:MsgDef",
                    VersionNumberMajor=2,
                    VersionNumberMinor=0,
                    SchemaID=1,
                    Priority=1,
                )
            ]
        )
        encoded = exi.to_exi(req, Namespace.SAP)
        print(f"SAP encode OK: {len(encoded)} bytes")
        print(f"Hex: {encoded.hex()}")
        
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        traceback.print_exc()
