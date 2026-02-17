import telnetlib
import time
import threading
import load_router_telnet


# TENTO KOD NAKONFIGURUJE ROUTERY AUTOMATICKY POMOCOU 
# INTERAKTÍVNEHO ROZHRANIA KTORE SA PODOBA REALNEMU CLI
# INFORMACIE MA NA ZÁKLADE EXCELU, KDE SU ZAZNAMY ROUTEROV 

routers_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI ROUTEROV"

def load_routers(routers_file: str) -> list:
    """
    Načíta zoznam routerov z Excel súboru.
    """
    return load_router_telnet.load_router_data(routers_file)


def _connect_one(router: dict, connections: dict, lock: threading.Lock, timeout: float = 5.0):
    hostname, ip, port = router['hostname'], router['server_ip'], router['port']
    try:
        tn = telnetlib.Telnet(ip, port, timeout=timeout)
        tn.write(b"\r\n\r\n")
        time.sleep(0.5)
        tn.read_until(b"#", timeout=1)
        with lock:
            connections[hostname] = tn
        print(f"✅ Pripojené k {hostname} ({ip}:{port})")
    except Exception as e:
        print(f"❌ Nepodarilo sa pripojiť k {hostname} ({ip}:{port}): {e}")


def connect_all(routers: list) -> dict:
    """
    Paralelné pripojenie k všetkým routerom.
    """
    connections, lock = {}, threading.Lock()
    threads = [threading.Thread(target=_connect_one, args=(r, connections, lock)) for r in routers]
    for t in threads: t.start()
    for t in threads: t.join()
    return connections


def get_current_prompt(tn: telnetlib.Telnet, wait: float = 0.5) -> str:
    """
    Získa aktuálny prompt odoslaním prázdneho riadku.
    """
    try:
        tn.write(b"\r\n")
        time.sleep(wait)
        raw = tn.read_until(b"#", timeout=1).decode('ascii', errors='ignore')
        return raw.splitlines()[-1].strip()
    except Exception:
        return ""


def _send_command(hostname: str, tn: telnetlib.Telnet, command: str, outputs: dict, lock: threading.Lock, wait: float):
    """
    Odošle príkaz jednomu zariadeniu a uloží výstup.
    """
    try:
        tn.read_very_eager()
        tn.write(command.encode('ascii') + b"\r\n")
        time.sleep(wait)
        raw = tn.read_very_eager().decode('ascii', errors='ignore')
        lines = raw.splitlines()

        if lines and lines[0].strip() == command: lines = lines[1:]
        if lines and '#' in lines[-1]: lines = lines[:-1]
        content = '\n'.join(lines).strip()
    except Exception as e:
        content = f"ERROR: {e}"
    with lock:
        outputs[hostname] = content


def send_to_all(connections: dict, command: str, wait: float = 1.0) -> dict:
    """
    Paralelne odošle príkaz všetkým pripojeniam a vráti slovník výstupov.
    """
    outputs, lock = {}, threading.Lock()
    threads = [threading.Thread(target=_send_command, args=(h, tn, command, outputs, lock, wait))
               for h, tn in connections.items()]
    for t in threads: t.start()
    for t in threads: t.join()
    return outputs


def check_and_print_errors(outputs: dict):
    """
    Okamžite vypíše chyby Cisco CLI (riadky začínajúce '%' ).
    """
    for host, content in outputs.items():
        for line in content.splitlines():
            if line.strip().startswith('%'):
                print(f"ERROR NA {host}: {line.strip()}")
                break


def display_outputs(outputs: dict):
    """
    Umožní interaktívny výber a zobrazenie výstupov.
    """
    available = list(outputs.keys())
    print(f"Routre: {available}")
    hosts = input("Zadajte hostname(y) routerov oddelené čiarkou (alebo 'all'): ").strip()
    to_show = available if hosts.lower()=='all' else [h.strip() for h in hosts.split(',') if h.strip() in outputs]
    for h in to_show:
        print(f"\n🔹 Výstup z {h}:\n{outputs[h]}")


def interactive_loop(connections: dict):
    """
    Hlavná slučka na zadávanie príkazov a spracovanie výstupov.
    """
    try:
        while True:
            first = next(iter(connections))
            prompt = get_current_prompt(connections[first])
            cmd = input(f"Zadajte príkaz (alebo 'QUIT'):\n{prompt} ")
            if cmd.upper() == 'QUIT': break
            outputs = send_to_all(connections, cmd)
            check_and_print_errors(outputs)
            if any(outputs[h].strip() for h in outputs):
                if input("Chcete vidieť výstupy? (y/n): ").strip().lower()=='y':
                    display_outputs(outputs)
            else:
                print("⚠️ Žiadne nové výstupy na zobrazenie.")
    finally:
        for tn in connections.values(): tn.close()
        print("✅ Všetky spojenia boli uzavreté.")


def main():
    routers = load_routers(routers_file)
    connections = connect_all(routers)
    if not connections:
        print("⚠️ Žiadne pripojenia, koniec.")
        return
    interactive_loop(connections)


if __name__ == '__main__':
    main()


