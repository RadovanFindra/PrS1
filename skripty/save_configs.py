import telnetlib  
import time
import concurrent.futures
import load_router_telnet  


# TENTO KOD ULOZI RUNNING CONFIG NA VSETKYCH ROUTEROCH

routers_file = "CESTA KDE SA NACHADZA EXCEL SO ZAZNAMAMI ROUTEROV"

def get_show_run(server_ip, port):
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


        send_command("write memory", 2)

        send_command("", 1)
        send_command("", 1)


        tn.close()

        print(f"✅ Configy boli uložené")

    except Exception as e:
        print(f"❌ Chyba pri Telnet spojení {server_ip}:{port}: {e}")

def run_parallel_show_run(routers_info, max_threads=10):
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

            futures.append(executor.submit(get_show_run, server_ip, port))

        concurrent.futures.wait(futures)


if __name__ == "__main__":

    routers_info = load_router_telnet.load_router_data(routers_file)

    run_parallel_show_run(routers_info, max_threads=10)
