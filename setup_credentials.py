import yaml
import os

config_path = 'config.yaml'

try:
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
except Exception as e:
    print(f"Error loading {config_path}: {e}")
    exit(1)

print("\n===================================================")
print("             CLIENT CREDENTIALS SETUP              ")
print("===================================================")
print("Create a secure username and password for this client.")
print("These will be used for both the NVR connection and the Web Preview.")
print("===================================================\n")

while True:
    user = input("Enter NEW Username: ").strip()
    if user:
        break
    print("Username cannot be empty. Please try again.")

while True:
    pwd = input("Enter NEW Password: ").strip()
    if pwd:
        break
    print("Password cannot be empty. Please try again.")

rtsp_port = input("Enter RTSP Port [Default: 8554]: ").strip() or "8554"
http_port = input("Enter HTTP/ONVIF Port [Default: 8080]: ").strip() or "8080"

config['rtsp']['username'] = user
config['rtsp']['password'] = pwd
config['rtsp']['port'] = int(rtsp_port)

if 'onvif' not in config:
    config['onvif'] = {}
config['onvif']['port'] = int(http_port)

with open(config_path, 'w') as f:
    yaml.dump(config, f, sort_keys=False)

with open("firewall_ports.txt", "w") as f:
    f.write(f"{http_port},{rtsp_port}")

print("\n[SUCCESS] Credentials and Ports saved successfully!")
print("===================================================\n")
