## Projektovanie sietí 1

### Intro

Tento dokument obsahuje informácie o skriptoch vytvorených študentom Filipom Šefčíkom, ktoré vypomáhajú pri riešení zadaní predmetu Projektovanie sietí 1. Zo začiatku si predstavíme vstupné súbory (Excelovské tabuľky), ktoré je potrebné do týchto skriptov vložiť aby fungovali správne. Následne budú predstavené samotné skripty a ich použitie. Skripty boli vytvorené v programovacom jazyku Python s úlohou sa napojiť skrz telnet na konzolu virtuálneho zariadenia a na ňom vykonať určité príkazy. Je to tak z dôvodu, pretože sme zadania tohto predmetu vypracovávali na fakultnom GNS3 serveri. .

---

### Vstupné dáda

Ako bolo spomínané v úvode, vstup do skriptov je vo forme excelovského súboru, ktorý obsahuje potrebné informácie, ktoré skript na svoje vykonanie potrebuje. Používajú sa 2 súbory a to sú **router.xlsx a interfaces.xlsx**. Názorné ukážky boli priložené v .zip medzi skriptami.

### Použité knižnice

V  skriptoch sme použili nasledovné knižnice jazyka Python:

1.	pandas - na načítanie Excelov
2.	telnetlib - na Telnet pripojenie
3.	time - na čakanie (pauzy) medzi príkazmi
4.	os - na správu adresárov a ciest k súborom
5.	concurrent.futures - na paralelizáciu Telnet spojení
6.	threading - alternatívna paralelizácia v niektorých skriptoch
7.	re - na spracovanie textu/regex
8.	datetime - na generovanie časových pečiatok
9.	subprocess - na spúšťanie GIT príkazov

### Routers.xlsx

Tento súbor je kľúčový pretože obsahuje základné informácie o tom, ako sa napojiť na virtuálne zariadenia v GNS3 serveri. Aj keď sa súbor volá „routers“, môžu sa tam dať dáta aj o switchoch napríklad. Názov vznikol skrz toho, že sa na zadaniach pracovalo len so smerovačmi.

Excelovský hárok obsahuje základné informácie o zariadeniach v troch stĺpcoch:

-	hostname,
-	IPv4 adresa (GNS servera),
-	port.

Tabuľka v skratke kopíruje tabuľku, ktorú môžete vidieť aj v dashboard-e GNS projektu. Tak ako to vidieť na obrázku.

![alt text](./img/excel1.png)
![alt text](./img/excel2.png)

Tieto informácie potom skript používa na napojenie sa do konzol týchto zariadení pomocou telnetu. Ideálne ak sú virtuálne zariadenia zapnuté.

### Interfaces.xlsx
Tento súbor aj keď menej používaný, no stále dôležitý, obsahuje informácie o rozhraniach zariadení v súbore Routers.xlsx a ich IP adresách. Súbor je rozdelený nasledovne:

- Hárok = hostname zariadenia,
    -	hostname (v tomto prípade nepodstatný ale je viac rozpoznateľné s ktorým zariadením sa pracuje),
    -	názov rozhrania,
    -	IPv4 adresa,
    -	maska.

--- 

##	Skripty
###	load_router_telnet.py
Tento skript obsahuje iba funkciu load_router_data a slúži iba na načítanie súboru Routers.xlsx. Slúži na zjednodušenie kódu keďže je vždy potrebné sa napojiť na zriadenia.

#### Použitie
Funkcia prijíma ako parameter cestu k súboru Routers.xlsx, ktorý si načíta a vráti zoznam s informáciami o routeroch. Používame ho tak, že súbor alebo funkciu importujeme kde potrebujeme a zavoláme potrebnú funkciu.

![alt text](./img/import1.png)

### get_show_runs.py
Tento skript používa údaje zo súboru Routers.xlsx na automatické pripojenie cez Telnet na každý router, paralelne spúšťa príkaz show run a ukladá výstupy do textových súborov pomenovaných podľa hostname zariadení.

#### Použitie
Pridajte súbor **Routers.xlsx** na definované miesto a upravte premennú routers_file (cesta k súboru). Taktiež v kóde sa nachádza premenná BASE_PATH, ktorá obsahuje cestu k priečinku, kde sa majú show-runy ukladať. (Ja som v tam vložil cestu k priečinku predmetu PrS1.)

Po spustení je potrebné zadať názov priečinka, kam sa majú výstupy uložiť (keď sa pracovalo na zadaní o OSPF, tak som zadal OSPF). Skript vytvorí alebo overí priečinok a následne uloží pre každý router jeho show run do {hostname}_show_run_output.txt.
Skript sa stará o paralelné spracovanie viacerých zariadení a automatizuje získanie konfigurácie z GNS3 servera. **(Z nejakého dôvodu mi tento skript fungoval správne až na druhý pokus...)**

### configure_interfaces.py
Tento skript načíta z Excel-ov informácie o rozhraniach a pripájajúcich sa routeroch, následne sa paralelne pripojí na každý router a automaticky nakonfiguruje IP adresy na zadaných rozhraniach.

#### Použitie
1.	Pripravte si dva Excel súbory:
    -	Routers.xlsx
    -	Interfaces.xlsx 
2.	V kóde nastavte premenné routers_file a interfaces_file na príslušné cesty k Excel súborom.
3.	Spustite skript
4.	Skript:
    -	Načíta zoznam routerov,
    -	Načíta pre každý router jeho rozhrania a IP adresy,
    -	Paralelne sa pripojí cez Telnet na každý router, vstúpi do režimu konfigurácie a pre každé rozhranie zadá príkazy: 
        1.	interface <názov>  
        2.	ip address <IP address> <Netmask> 
        3.	no shutdown 
        4.	exit  
    -	Uloží zmeny príkazom write memory a odhlási sa.

Týmto spôsobom automaticky nakonfigurujete IP adresy na všetky zariadenia z GNS3 projektu.

###	apply_show_run.py
Tento skript preberá exporty z show run z priečinka, ktorý zadáte, a automaticky ich aplikuje ako konfiguráciu späť na vaše zariadenia cez podľa zoznamu v Routers.xlsx. Pred tým, než sa konfigurácia odošle, skript upraví pôvodný výstup show run – odstráni hlavičky, odstráni komentáre, doplní príkazy tam, kde chýbajú.

Tento skript bol pripravený pre prípad, že by sa stratila konfigurácia zo zariadenia ale mali sme ju uloženú u seba. V krátkosti robí opak toho, čo skript get_show_runs. 

####	Použitie
1.	Pripravte súbory
    -	Umiestnite váš Excel súbor Routers.xlsx na ceste, ktorú nastavíte v premennej routers_file.
    -	Upravte premennú BASE_PATH na koreňový priečinok, v ktorom sa nachádza podpriečinok s exportmi show run.
2.	Spustite skript
3.	Zadajte názov priečinka
    -	Po spustení vás skript vyzve:
        1.	„Zadaj názov priečinka, kde sú uložené konfigurácie:“
    -	Zadajte názov podpriečinka (napr. OSPF_exports), skript overí jeho existenciu v rámci BASE_PATH.
4.	Aplikácia konfigurácie
    -	Skript načíta každý súbor <hostname>_show_run_output.txt, vyčistí jeho obsah a paralelne sa pripojí na všetky zariadenia podľa Routers.xlsx.
    -	Na každé zariadenie aplikuje riadky konfigurácie, uloží ju a ukončí pripojenie.

Týmto spôsobom rýchlo a hromadne nasadíte svoju existujúcu konfiguráciu späť na všetky virtuálne zariadenia.

###	save_configs.py
Tento skript sa používal na ukladanie bežiacej konfigurácie na všetkých zariadeniach zo zoznamu v súbore Routers.xlsx. 

####	Použitie
1.	Nastavte premennú routers_file na cestu k Routers.xlsx
2.	Spustite skript

Týmto spôsobom zabezpečíte, že všetky vaše virtuálne zariadenia majú aktuálnu konfiguráciu uloženú aj po reštarte.

###	configure_on_all.py
Tento skript automaticky nakonfiguruje všetky routery podľa záznamov v Exceli bez potreby interaktívneho zadávania. Na základe súborov Routers.xlsx a Interfaces.xlsx sa paralelne pripojí cez Telnet na každý router a vykoná definované príkazy (napr. nastavenie IP rozhraní, uloženie konfigurácie). 

#### Použitie
Najviac užitočný bol tento skript vtedy, keď bolo potrebné vykonať úplne rovnaké príkazy na všetkých zariadeniach. Napríklad „ip pim sparse-dense-mode“ na všetkých rozhraniach. Používa sa nasledovne:

1.	Pripravte Excel súbory
    -	Routers.xlsx 
    -	Interfaces.xlsx 
2.	Nastavte cesty a pridajte príkazy
    -	V skripte upravte premenné:
        1.	routers_file = "CESTA_K_ROUTERS.XLSX"
        2.	interfaces_file = "CESTA_K_INTERFACES.XLSX"
    -	Následne nájdite pasáž na obrázku:
    ![alt text](./img/pasaz1.png)
    -	Pridajte príkazy, ktoré chcete aby sa vykonali. Použite na to funkciu send_command ako vidíte aj na obrázku. Funkcia prijíma 2 parametre: 
        1.	znenie príkazu ako text (napr. “no ip domain lookup“),
        2.	čas čakania po zadaní príkazu (v sekundách, nepovinný parameter).
        3.	Spustite skript

Týmto spôsobom rýchlo nasadíte jednotné nastavenia na všetky vaše virtuálne zariadenia bez ručného prepínania a zadávania príkazov pre každý router zvlášť. Výhoda skriptu je to, že pomocou súboru Interfaces.xlsx viete presne definovať, na akých rozhraniach konkrétneho routera sa majú príkazy použiť. 


###	configure_at_once.py

Tento skript Vám umožní hromadne otvoriť Telnet spojenia na všetky routery, ktorých zoznam máte v Exceli, a následne interaktívne zadávať príkazy do všetkých zariadení naraz, s možnosťou okamžite vidieť výstupy alebo chyby. V skratke tento skript vám dovolí interaktívne konfigurovať viacero zariadení pomocou jedného CLI. 

####	Použitie
1.	Pripravte Routers.xlsx
2.	Nastavte cestu k spomínanému excelu (routers_file)
3.	Spustite
4.	Interaktívna práca
    -   spustení sa skript paralelne pripojí ku všetkým routerom a vypíše stav pripojenia.
    -   V okamihu, keď sú spojenia otvorené, Vás skript vyzve na zadanie príkazu (napr. show ip interface brief).
    -   Zadaný príkaz sa odošle súčasne do všetkých pripojených zariadení.
    -   Skript automaticky skontroluje, či sa nevyskytli chyby Cisco CLI (riadky začínajúce %) a vypíše Vám ich.
    -   Následne sa opýta, či chcete zobraziť výstupy; po potvrdení môžete zvoliť, pre ktoré routery sa majú výstupy vypísať.
    -   Príklad na obrázku:
![](./img/priklad1.png)
5.	Ukončenie
    -  Pre ukončenie jednoducho zadajte QUIT. Skript potom uzavrie všetky Telnet spojenia a skončí.

Týmto spôsobom zvládnete interaktívne testovať akékoľvek príkazy na všetkých vašich zariadeniach naraz bez potreby prepínať sa manuálne medzi jednotlivými Telnet oknami.

###	push_to_github.py

Tento skript je jediný, ktorý nevykonáva nič s virtuálnymi zariadeniami alebo GNS, skôr som ho používal na zálohovanie dát v prípade lokálneho výpadku. (Môj notebook to už fyzicky nezvláda a neverím mu.) Skript vykoná nasledujúce kroky v lokálnom GIT repozitári a odošle ich na vzdialený GitHub:

1.	prepne sa do zadaného priečinka s vaším projektom
2.	vykoná git add . (pridá všetky zmenené súbory)
3.	vytvorí commit s automaticky generovanou správou obsahujúcou aktuálny dátum a čas (Script commit 15-04_23-49)
4.	pošle zmeny na vetvu main vzdialeného repozitára origin (default nastavenie)
5.	vypíše potvrdenie o úspešnom pushnutí, alebo chybu v prípade neúspechu
6.	čaká na stlačenie Enter pre ukončenie (aby ste videli výstup v konzole)

####	Použitie
1.	Upravte cestu k repozitáru (premenná repo_path).
2.	Spustite skript.
3.	Skript vykoná svoju úlohu a stlačte tlačidlo Enter.
