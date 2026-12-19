"""Test EXI codec with the Pydantic compatibility fix applied."""
import sys
import os

os.environ["PYTHONIOENCODING"] = "utf-8"
for jdk_dir in [r"C:\Program Files\Microsoft\jdk-21.0.12.1-hotspot\bin",
                r"C:\Program Files\Microsoft\jdk-21\bin"]:
    if os.path.isdir(jdk_dir):
        os.environ["Path"] = jdk_dir + ";" + os.environ.get("Path", "")
        break

# Apply the fix BEFORE any iso15118 import
import fix_exi_compat

# Now import the codec
sys.path.insert(0, ".")

# Force reimport of the codec module
import importlib
if "connection.codec" in sys.modules:
    del sys.modules["connection.codec"]
if "connection" in sys.modules:
    del sys.modules["connection"]

# Reimport with the patch active
from connection.codec import _patch_py4j_jar_lookup, _patch_relaxed_sa_schedule_tuple_id
_patch_py4j_jar_lookup()

from iso15118.shared.exi_codec import EXI
from iso15118.shared.exificient_exi_codec import ExificientEXICodec
from iso15118.shared.settings import load_shared_settings

load_shared_settings()
print("load_shared_settings() OK")

_patch_relaxed_sa_schedule_tuple_id()

exi = EXI()
exi.set_exi_codec(ExificientEXICodec())
print("EXI codec initialized!")

# Test encode SAP request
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

# Decode it back
decoded = exi.from_exi(encoded, Namespace.SAP)
print(f"SAP decode OK: {decoded}")

# Test DIN message encode
from iso15118.shared.messages.din_spec.body import Body, get_msg_type
from iso15118.shared.messages.din_spec.header import MessageHeader
from iso15118.shared.messages.din_spec.msgdef import V2GMessage
from iso15118.shared.messages.enums import Namespace

msg_cls = get_msg_type("SessionSetupReq")
body_instance = msg_cls(EVCCID="0011223344556677")
body = Body(SessionSetupReq=body_instance)
header = MessageHeader(SessionID="00")
v2g_msg = V2GMessage(Header=header, Body=body)
din_encoded = exi.to_exi(v2g_msg, Namespace.DIN_MSG_DEF)
print(f"DIN SessionSetupReq encode OK: {len(din_encoded)} bytes")
print(f"Hex: {din_encoded.hex()}")

print("\nEXI codec is fully functional!")
