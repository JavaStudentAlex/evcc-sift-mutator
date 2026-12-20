"""Quick dependency check for Windows hardware mode."""
import sys
print(f"Python: {sys.version}")
print(f"Platform: {sys.platform}")

errors = []
try:
    import can
    print(f"python-can: {can.__version__}")
except ImportError as e:
    errors.append(f"python-can: {e}")

try:
    import scapy
    print(f"scapy: OK ({scapy.__version__ if hasattr(scapy, '__version__') else 'imported'})")
except ImportError as e:
    errors.append(f"scapy: {e}")

try:
    import pyslac
    print(f"pyslac: OK")
except ImportError as e:
    errors.append(f"pyslac: {e}")

try:
    import iso15118
    print(f"iso15118: OK")
except ImportError as e:
    errors.append(f"iso15118: {e}")

try:
    import py4j
    print(f"py4j: {py4j.__version__ if hasattr(py4j, '__version__') else 'OK'}")
except ImportError as e:
    errors.append(f"py4j: {e}")

# Check java
import shutil
java_path = shutil.which("java")
print(f"Java: {java_path or 'NOT FOUND'}")

# Check IXXAT CAN interface
try:
    from can.interfaces.ixxat import IXXATBus
    print(f"IXXAT CAN interface: available")
except Exception as e:
    print(f"IXXAT CAN interface: {e}")

# Check connection capabilities
sys.path.insert(0, ".")
try:
    from connection import capability_summary
    caps = capability_summary()
    print(f"Capabilities: {caps}")
except Exception as e:
    print(f"Capabilities check error: {e}")

if errors:
    print(f"\nMISSING: {errors}")
else:
    print("\nAll hardware dependencies present!")
