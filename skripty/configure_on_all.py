import pandas as pd
import telnetlib 
import time
import threading
import load_router_telnet 
import re

# TENTO KOD NAKONFIGURUJE ROUTERY AUTOMATICKY
# NA ZÁKLADE EXCELU, KDE SU ZAZNAMY ROUTEROV A INTERFACE-OCH
# PRIKAZY KTORE SA MAJU VYKONAT SA DEFINUJÚ V KÓDE
# ROZDIEL S CONFIG_AT_ONCE.PY JE V TOM, ŽE TO NIE JE INTERAKTÍVNE BEZ POUŽITIA INPUTOV

routers_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI ROUTEROV"
interfaces_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI INTERFACE-OV"

def extract_number(hostname):
    match = re.match(r'R(\d+)', hostname)
    if match:
        return int(match.group(1))
    return None 

def load_interfaces_from_excel(file_path, routers):
    """
    Načíta informácie o rozhraniach (interface) a IP adresách pre routery z Excelu.

    :param file_path: Cesta k Excel súboru s interface-mi
    :param routers: Zoznam routerov (z `load_router_data()`)
    :return: Slovník, kde kľúč je názov routera a hodnota je zoznam jeho interfaceov
    """
    try:
        xls = pd.ExcelFile(file_path)
        
        routers_interfaces = {}

        for router in routers:
            sheet_name = router["hostname"]  
            
            if sheet_name not in xls.sheet_names:
                print(f"⚠️ Hárok '{sheet_name}' neexistuje v súbore {file_path}, preskakuje sa.")
                continue

            df = xls.parse(sheet_name)

            expected_columns = ["Router", "Interface", "IP address", "Netmask"]
            if not all(col in df.columns for col in expected_columns):
                print(f"⚠️ Hárok '{sheet_name}' nemá správny formát, preskakuje sa.")
                continue
            
            interfaces = []
            for _, row in df.iterrows():
                interfaces.append({
                    "interface": row["Interface"],
                    "ip_address": row["IP address"],
                    "netmask": row["Netmask"]
                })

            routers_interfaces[sheet_name] = interfaces

        return routers_interfaces
    
    except Exception as e:
        print(f"❌ Chyba pri načítaní interfaceov: {e}")
        return {}

def print_router_info(routers_info, interfaces_info):
    """
    Vypíše informácie o routeroch a ich interface-och.

    :param routers_info: Zoznam routerov s IP a portmi
    :param interfaces_info: Slovník interface-ov pre každý router
    """
    for router in routers_info:
        hostname = router["hostname"]
        server_ip = router["server_ip"]
        port = router["port"]

        print(f"🔹 Router: {hostname} (Server IP: {server_ip}, Port: {port})")

        if hostname in interfaces_info:
            for iface in interfaces_info[hostname]:
                print(f"  ↳ {iface['interface']} - {iface['ip_address']} / {iface['netmask']}")
        else:
            print("  ⚠️ Žiadne interface-y nenájdené pre tento router!")

        print()

def configure_router_telnet(server_ip, port, interfaces, hostname):
    """
    Pripojí sa k routeru cez Telnet a nakonfiguruje jeho rozhrania.

    :param server_ip: IP adresa servera, kde beží Telnet pripojenie
    :param port: Port, na ktorom je Telnet dostupný
    :param interfaces: Zoznam interface-ov s IP adresami a maskami
    """
    try:

        tn = telnetlib.Telnet(server_ip, port, timeout=5)

        def send_command(command, wait=0.5):
            tn.write(command.encode("ascii") + b"\r\n") 
            time.sleep(wait)
            tn.read_until(b"#", timeout=2)  

        tn.write(b"\r\n\r\n")
        time.sleep(1)
        router_id = extract_number(hostname)
        
        send_command("enable", 1)
        send_command("configure terminal", 1)

        #############################
        # V TEJTO CASTI MOZETE DAT  #
        # PRIKAZY, KTORE SA UROBIA  #
        # NA VSETKYCH ROUTEROCH     #
        #############################

        send_command("do write memory", 2)
        send_command("exit", 1)


        tn.close()

    except Exception as e:
        print(f"❌ Chyba pri konfigurácii Telnet na {server_ip}:{port}: {e}")


def run_parallel_telnet(routers_info, interfaces_info):
    """
    Spustí konfiguráciu routerov paralelne pomocou `threading.Thread`.

    :param routers_info: Zoznam routerov s IP a portmi
    :param interfaces_info: Interface konfigurácie pre každý router
    """
    threads = []

    for router in routers_info:
        hostname = router["hostname"]
        server_ip = router["server_ip"]
        port = router["port"]

        if hostname in interfaces_info:
            thread = threading.Thread(target=configure_router_telnet, args=(server_ip, port, interfaces_info[hostname], hostname))
            thread.start()
            threads.append(thread)
        else:
            print(f"⚠️ Router {hostname} nemá žiadne interface-y na konfiguráciu.")

    for thread in threads:
        thread.join()

    print("✅ Všetky routery boli nakonfigurované paralelne.")


if __name__ == "__main__":

    routers_info = load_router_telnet.load_router_data(routers_file)

    interfaces_info = load_interfaces_from_excel(interfaces_file, routers_info)

    run_parallel_telnet(routers_info, interfaces_info)
