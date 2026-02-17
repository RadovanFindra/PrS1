import telnetlib 
import time
import concurrent.futures
import os  
import load_router_telnet  

# TENTO KOD ZÍSKA 'SHOW RUN' Z ROUTEROV A ULOŽÍ ICH DO PRIECINKA

BASE_PATH = "CESTA KDE SA NACHADZA HLAVNY PRIECINOK SO SHOW RUN-MI"
routers_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI ROUTEROV"

def get_valid_directory():
    """
    Opýta sa používateľa na názov priečinka, ak neexistuje, vytvorí ho.
    """
    while True:
        folder_name = input("Zadaj názov priečinka pre uloženie výstupov: ").strip()
        if not folder_name:
            print("❌ Názov priečinka nemôže byť prázdny!")
            continue

        full_path = os.path.join(BASE_PATH, folder_name)

        if not os.path.exists(full_path):
            os.makedirs(full_path)
            print(f"📂 Priečinok '{full_path}' bol vytvorený.")

        return full_path

def get_show_run(server_ip, port, save_path):
    """
    Pripojí sa cez Telnet na router, vykoná 'show run' a uloží výstup do súboru.

    :param server_ip: IP adresa servera
    :param port: Telnet port
    :param save_path: Cesta, kde sa majú ukladať výstupy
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
        send_command("end", 1)
        send_command("terminal length 0", 1)


        send_command("show run | include ^hostname", 2)
        hostname_output = tn.read_very_eager().decode('utf-8')

        hostname = "unknown_device"
        for line in hostname_output.splitlines():
            line = line.strip()
            if line.startswith("hostname"):
                parts = line.split()
                if len(parts) >= 2:
                    hostname = parts[1]
                break

        tn.write(b"show run\r\n")  
        time.sleep(10)


        output = tn.read_very_eager().decode('utf-8')


        tn.close()

        file_name = os.path.join(save_path, f"{hostname}_show_run_output.txt")
        with open(file_name, "w", encoding="utf-8") as f:
            f.write(output)

        print(f"✅ Výstup 'show run' pre {hostname} bol uložený do {file_name}")

    except Exception as e:
        print(f"❌ Chyba pri Telnet spojení {server_ip}:{port}: {e}")

def run_parallel_show_run(routers_info, save_path, max_threads=10):
    """
    Spustí paralelné Telnet pripojenia na získanie 'show run' z viacerých routerov.

    :param routers_info: Zoznam routerov s IP a portmi
    :param save_path: Cesta na uloženie súborov
    :param max_threads: Maximálny počet paralelných Telnet spojení
    """
    with concurrent.futures.ThreadPoolExecutor(max_threads) as executor:
        futures = []
        for router in routers_info:
            server_ip = router["server_ip"]
            port = router["port"]

            futures.append(executor.submit(get_show_run, server_ip, port, save_path))


        concurrent.futures.wait(futures)

    print("✅ Všetky 'show run' výstupy boli získané a uložené.")


if __name__ == "__main__":

    routers_info = load_router_telnet.load_router_data(routers_file)

    save_directory = get_valid_directory()

    run_parallel_show_run(routers_info, save_directory, max_threads=10)
