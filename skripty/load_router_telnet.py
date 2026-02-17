import pandas as pd

# tato funkcia načíta údaje o routeroch z Excel súboru
# kedže sa používa viackrát, je to v samostatnom súbore, ktorý sa importuje

def load_router_data(file_path, sheet_name=0):
    """
    Načíta údaje o routeroch z Excel súboru.

    :param file_path: Cesta k Excel súboru
    :param sheet_name: Názov alebo index hárku (default = 0, prvý hárok)
    :return: Zoznam slovníkov s routermi (hostname, server_ip, port)
    """
    try:
        xls = pd.ExcelFile(file_path)
        
        df = xls.parse(sheet_name)

        expected_columns = ["Hostname", "Server IP", "port"]
        if not all(col in df.columns for col in expected_columns):
            raise ValueError(f"Excel súbor neobsahuje očakávané stĺpce: {expected_columns}")

        routers_list = []
        for _, row in df.iterrows():
            routers_list.append({
                "hostname": row["Hostname"],
                "server_ip": row["Server IP"],
                "port": int(row["port"]) 
            })

        return routers_list
    
    except Exception as e:
        print(f"Chyba pri načítaní údajov: {e}")
        return []

