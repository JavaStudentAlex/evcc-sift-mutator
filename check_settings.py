import fix_exi_compat
import iso15118.shared.settings as s
print(type(s.shared_settings))
print(s.shared_settings)
print("MESSAGE_LOG_JSON" in dir(s))
print("MESSAGE_LOG_EXI" in dir(s))
# Check if shared_settings is already populated
if hasattr(s.shared_settings, 'items'):
    for k, v in s.shared_settings.items():
        print(f"  {k}: {v}")
elif hasattr(s.shared_settings, '__dict__'):
    for k, v in vars(s.shared_settings).items():
        if not k.startswith('_'):
            print(f"  {k}: {v}")
# Check if SettingKey exists
if hasattr(s, 'SettingKey'):
    print(f"SettingKey: {s.SettingKey}")
else:
    print("No SettingKey enum - settings are module-level constants")
