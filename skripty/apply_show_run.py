import telnetlib
import time
import concurrent.futures
import os  
import load_router_telnet  

# TENTO KOD APLIKUJE 'SHOW RUN' NA ROUTERY AUTOMATICKY

BASE_PATH = "CESTA KDE SA NACHADZA HLAVNY PRIECINOK SO SHOW RUN-MI"
routers_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI ROUTEROV"

def get_valid_directory():
    """
    Opýta sa používateľa na názov priečinka, kde sú presne uložené konfiguračné súbory.
    """
    while True:
        folder_name = input("Zadaj názov priečinka, kde sú uložené konfigurácie: ").strip()
        if not folder_name:
            print("❌ Názov priečinka nemôže byť prázdny!")
            continue

        full_path = os.path.join(BASE_PATH, folder_name)

        if not os.path.exists(full_path):
            print(f"❌ Priečinok '{full_path}' neexistuje! Skús znova.")
            continue

        return full_path

def clean_show_run(config_lines):
    """
    Upravi `show run` konfiguráciu:
    - Odstráni riadky pred 'version'
    - Pridá 'no shutdown' na interface, kde chýba 'shutdown'
    - Zabezpečí, že posledný príkaz je 'end'
    """
    cleaned_lines = []
    inside_interface = False
    has_shutdown = False
    found_version = False

    for line in config_lines:
        line = line.strip()

        if not line:
            continue


        if line.startswith("!"):
            continue

        if "version" in line:
            found_version = True
        
        if not found_version:
            continue


        if line.startswith("interface "):
            if inside_interface and not has_shutdown:
                cleaned_lines.append(" no shutdown") 
            inside_interface = True
            has_shutdown = False 
        
        if inside_interface:
            if "shutdown" in line:
                has_shutdown = True
            if line == "!":
                if not has_shutdown:
                    cleaned_lines.append(" no shutdown") 
                inside_interface = False  

        if line in ["Building configuration...", "Current configuration :"]:
            continue
        
        cleaned_lines.append(line)

    return cleaned_lines

def apply_config_to_router(server_ip, port, config_file):
    """
    Pripojí sa cez Telnet na router a aplikuje upravenú konfiguráciu.

    :param server_ip: IP adresa servera
    :param port: Telnet port
    :param config_file: Cesta k súboru s konfiguráciou
    """
    try:
        print(f"🔌 Pripájam sa na {server_ip}:{port} cez Telnet...")

        tn = telnetlib.Telnet(server_ip, port, timeout=10)

        def send_command(command, wait=0.5):
            tn.write(command.encode("ascii") + b"\r\n")
            time.sleep(wait)
            tn.read_until(b"#", timeout=2)  

        send_command("", 1)
        send_command("", 1)

        send_command("enable", 1)
        send_command("configure terminal", 1)

        with open(config_file, "r", encoding="utf-8") as f:
            raw_config_lines = f.readlines()

        config_lines = clean_show_run(raw_config_lines)

        print(f"📜 Aplikujem konfiguráciu z {config_file}...")

        for line in config_lines:
            send_command(line, 0.3)

        send_command("end", 1)
        send_command("write memory", 2)  
        send_command("", 1)

        print(f"✅ Konfigurácia bola úspešne aplikovaná na {server_ip}:{port}")

        tn.close()

    except Exception as e:
        print(f"❌ Chyba pri aplikovaní konfigurácie na {server_ip}:{port}: {e}")

def run_parallel_config_upload(routers_info, config_path, max_threads=10):
    """
    Spustí paralelné Telnet pripojenia na aplikovanie konfigurácií na viacerých routeroch.

    :param routers_info: Zoznam routerov s IP a portmi
    :param config_path: Cesta k priečinku s konfiguráciami
    :param max_threads: Maximálny počet paralelných Telnet spojení
    """
    with concurrent.futures.ThreadPoolExecutor(max_threads) as executor:
        futures = []
        for router in routers_info:
            hostname = router["hostname"]
            server_ip = router["server_ip"]
            port = router["port"]

            config_file = os.path.join(config_path, f"{hostname}_show_run_output.txt")

            if os.path.exists(config_file):
                print(f"📤 Načítavam konfiguráciu pre {hostname} ({server_ip}:{port})...")
                futures.append(executor.submit(apply_config_to_router, server_ip, port, config_file))
            else:
                print(f"⚠️ Konfiguračný súbor pre {hostname} neexistuje v {config_path}, preskakuje sa.")

        concurrent.futures.wait(futures)

    print("✅ Všetky konfigurácie boli aplikované.")

if __name__ == "__main__":

    routers_info = load_router_telnet.load_router_data(routers_file)

    config_directory = get_valid_directory()

    run_parallel_config_upload(routers_info, config_directory, max_threads=10)
