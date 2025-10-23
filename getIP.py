import time
import os
import subprocess
import requests
import tarfile

# Define constants
TOR_TAR = "tor-expert-bundle.tar.gz"
TOR_INSTALL_PATH = os.path.join(os.environ['USERPROFILE'], "Tor")
TOR_URL = "https://archive.torproject.org/tor-package-archive/torbrowser/13.5.5/tor-expert-bundle-windows-x86_64-13.5.5.tar.gz"

def is_tor_running():
    """Check if Tor is already running."""
    try:
        output = subprocess.check_output('tasklist', shell=True, text=True)
        return "tor.exe" in output
    except Exception:
        return False

def is_tor_installed():
    """Check if Tor is installed."""
    try:
        check_tor = subprocess.check_output('where tor', shell=True)
        return True
    except subprocess.CalledProcessError:
        return False

def install_tor():
    """Download and install Tor."""
    tor_exe_path = os.path.join(TOR_INSTALL_PATH, "tor", "tor.exe")
    if os.path.exists(tor_exe_path):
        return

    if not os.path.exists(TOR_INSTALL_PATH):
        os.makedirs(TOR_INSTALL_PATH)

    response = requests.get(TOR_URL, stream=True)
    tor_tar_path = os.path.join(TOR_INSTALL_PATH, TOR_TAR)

    with open(tor_tar_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    with tarfile.open(tor_tar_path, 'r:gz') as tar_ref:
        tar_ref.extractall(TOR_INSTALL_PATH)

def start_tor():
    """Start Tor."""
    tor_exe_path = None
    for root, dirs, files in os.walk(TOR_INSTALL_PATH):
        if "tor.exe" in files:
            tor_exe_path = os.path.join(root, "tor.exe")
            break

    if tor_exe_path:
        subprocess.Popen([tor_exe_path,
                          '--ControlPort', '9051',
                          '--CookieAuthentication', '1'],
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL,
                         shell=True)
        time.sleep(3)
        return True
    else:
        return False

def ma_ip():
    """Get the current IP address using Tor."""
    url = 'http://checkip.amazonaws.com'
    proxies = dict(http='socks5://127.0.0.1:9050', https='socks5://127.0.0.1:9050')
    get_ip = requests.get(url, proxies=proxies)
    return get_ip.text.strip()

def is_circuit_connected():
    """Check if the Tor circuit is connected by fetching the current IP."""
    try:
        url = 'http://checkip.amazonaws.com'
        proxies = dict(http='socks5://127.0.0.1:9050', https='socks5://127.0.0.1:9050')
        response = requests.get(url, proxies=proxies, timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        return False

def change_ip():
    """Check if the Tor circuit is connected and request a new IP if needed."""
    if is_circuit_connected():
        current_ip = ma_ip()  # Get the current IP if the circuit is connected
        print(f'[!] The current IP is usable: {current_ip}')  # Display only this log
        return current_ip  # Return the usable IP without changing it
    else:
        # Stop Tor without printing messages
        subprocess.run("taskkill /f /im tor.exe", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)
        start_tor()  # Start Tor
        time.sleep(2)  # Wait for Tor to start
        new_ip = ma_ip()  # Get the new IP
        print(f'[!] The current IP is usable: {new_ip}')  # Display only this log
        return new_ip  # Return the new IP

def main():
    """Main function to execute the Tor IP change script."""
    if is_tor_running():
        # Terminate existing Tor instance without printing messages
        subprocess.run("taskkill /f /im tor.exe", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)

    if not is_tor_installed():
        install_tor()

    start_tor()

    # Check the IP without a loop, as you requested.
    current_ip = change_ip()  # Check circuit and possibly change IP
    time.sleep(2)

if __name__ == "__main__":
    main()