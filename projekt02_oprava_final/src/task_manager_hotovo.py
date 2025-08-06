import mysql.connector
from mysql.connector import Error

def pripojeni_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="1111",
            database="Task_manager"
        )
    except Error as e:
        print(f"Chyba při připojení k databázi: {e}")
        raise

def main():
    conn = pripojeni_db()
    if not conn:
        print("Program bude ukončen, spojení se nepodařilo.")
        return

    try:
        vytvoreni_tabulky(conn)
        hlavni_menu(conn)

    finally:
        conn.close()
        print("DB spojení uzavřeno.")

def vytvoreni_tabulky(conn):
    kurzor = conn.cursor()
    kurzor.execute("""
    CREATE TABLE IF NOT EXISTS ukoly (
        UkolID INT PRIMARY KEY AUTO_INCREMENT,
        Nazev VARCHAR(50) NOT NULL,
        Popis VARCHAR(50) NOT NULL,
        Stav ENUM('Nezahájeno', 'Hotovo', 'Probíhá') NOT NULL DEFAULT 'Nezahájeno',
        Vytvoreno DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    kurzor.close()

def pridat_ukol(conn, nazev, popis):
    if not nazev or not popis:
        raise ValueError("Musíš vyplnit název i popis.")
    kurzor = conn.cursor()
    kurzor.execute(
        "INSERT INTO ukoly (Nazev, Popis) VALUES (%s, %s)",
        (nazev, popis)
        )
    conn.commit()
    new_id = kurzor.lastrowid
    kurzor.close()
    message = f"\nÚkol byl úspěšně přidán (ID: {new_id})."
    return message, new_id

def zobrazit_ukoly(conn):
    kurzor = conn.cursor()
    kurzor.execute("SELECT UkolID, Nazev, Popis, Stav FROM ukoly WHERE Stav = 'Nezahájeno' OR Stav = 'Probíhá'")
    print("\nSeznam úkolů:")
    for row in kurzor.fetchall():
        print(f"ID {row[0]} - {row[1]}: {row[2]} ({row[3]})")
    kurzor.close()

def aktualizovat_ukol(conn, ukol_k_aktualizaci_ID, novy_stav):
    kurzor = conn.cursor()
    kurzor.execute(
        "UPDATE ukoly SET Stav = %s WHERE UkolID = %s",
        (novy_stav, ukol_k_aktualizaci_ID)
    )
    if kurzor.rowcount == 0: # rowcount vrací počet řádků ovlivněných posledním SQL příkazem
        raise ValueError(f"Úkol s ID {ukol_k_aktualizaci_ID} neexistuje.")
    conn.commit()
    kurzor.close()
    return (f"\nÚkol s ID {ukol_k_aktualizaci_ID} byl změněn na stav {novy_stav}.")

def odstranit_ukol(conn, ukol_k_odstraneni_ID):
    kurzor = conn.cursor()
    sql = "DELETE FROM ukoly WHERE UkolID = %s"
    kurzor.execute(sql, [ukol_k_odstraneni_ID])
    if kurzor.rowcount == 0: # rowcount vrací počet řádků ovlivněných posledním SQL příkazem
        raise ValueError(f"Úkol s ID {ukol_k_odstraneni_ID} neexistuje.")
    conn.commit()
    kurzor.close()
    return (f"\nÚkol s ID {ukol_k_odstraneni_ID} byl úspěšně odstraněn.")

def pokracovat(kam):
    pokracovat = input(f"\nChceš vybrat nový úkol {kam}? (a/n): ").strip().lower()
    if pokracovat == "a":
        return True

def nabidka_hlavni_menu():
    print("\nHlavní nabídka")
    print("1. Přidat úkol")
    print("2. Zobrazit úkoly")
    print("3. Aktualizovat úkol")
    print("4. Odstranit úkol")
    print("5. Ukončit program\n")

def ziskej_ukoly_ke_zpracovani(conn, ucel):
    sql = "SELECT UkolID, Nazev, Stav FROM ukoly"
    if ucel == "odstraneni":
        sql = "SELECT UkolID, Nazev, Popis, Stav FROM ukoly"
    kurzor = conn.cursor()
    kurzor.execute(sql)
    ukoly = kurzor.fetchall()
    valid_IDs = [row[0] for row in ukoly]
    return {"ukoly": ukoly, "valid_IDs": valid_IDs}

def zobrazit_seznam_ukolu_k_aktualizaci(ukoly):
    print("\nSeznam úkolů:")
    for row in ukoly:
        print(f"ID {row[0]} - {row[1]} ({row[2]})")

def cislo_ukolu_ke_zpracovani(valid_IDs, ucel):
    if ucel == "odstranit":
        ucel = "trvale odstranit"
    try:
        ukol_k_aktualizaci = int(input(f"\nZadej ID úkolu, který chceš {ucel}: "))
        if ukol_k_aktualizaci in valid_IDs:
            return ukol_k_aktualizaci
        else:
            print("\nZadej platné ID úkolu!")
    except ValueError:
        print("\nZadej číslo!")

def ziskej_novy_stav():
    moznosti_aktualizace = {"1": "Probíhá", "2": "Hotovo"}
    while True:
        print("\nZvol nový stav:")
        for cislo, stav in moznosti_aktualizace.items():
            print(f"  {cislo}. {stav}")
        volba = input("\nTvá volba (1/2): ")
        if volba in moznosti_aktualizace:
           return moznosti_aktualizace[volba]
        else:
            print("Neplatná volba, zvol nový stav.")

def zobrazit_seznam_ukolu_k_odstraneni(ukoly):
    print("\nSeznam úkolů:")
    for row in ukoly:
        print(f"ID {row[0]} - {row[1]}: {row[2]} ({row[3]})")

def hlavni_menu(conn):
    while True:
        # skip je pomocná proměnná pro účely návratu do hlavní iterace:
        skip = False
        nabidka_hlavni_menu()

        volba = input("Zadej volbu: ")

        # Přidat úkol:
        if volba == "1":
            nazev = input("\nZadej název úkolu: ")
            popis = input("\nZadej popis úkolu: ")

            try:
                message, new_ID = pridat_ukol(conn, nazev, popis)
                print(message)

            except ValueError as e:
                print(f"\n{e}")

        # Zobrazit úkoly:
        elif volba == "2":
            zobrazit_ukoly(conn)

        # Aktualizovat úkol:
        elif volba == "3":
            ukoly_data = ziskej_ukoly_ke_zpracovani(conn, "aktualizace")

            if not ukoly_data["valid_IDs"]:
                print("\nŽádné úkoly k aktualizaci.")
                continue

            while True:
                zobrazit_seznam_ukolu_k_aktualizaci(ukoly_data["ukoly"])

                ukol_k_aktualizaci = cislo_ukolu_ke_zpracovani(ukoly_data["valid_IDs"], "aktualizovat")
                if isinstance(ukol_k_aktualizaci, int):
                    break

                if pokracovat("k aktualizaci"):
                    continue

                # využití proměnné skip, abych se dostala zpět do hlavního menu:
                else:
                    skip = True
                    break
            if skip:
                continue

            novy_stav = ziskej_novy_stav()

            potvrzeni_aktualizace = aktualizovat_ukol(conn, ukol_k_aktualizaci, novy_stav)
            print(potvrzeni_aktualizace)

        # smazat úkol:
        elif volba == "4":
            ukoly_data_smazat = ziskej_ukoly_ke_zpracovani(conn, "odstraneni")

            if not ukoly_data_smazat["valid_IDs"]:
                print("\nŽádné úkoly k odstranění.")
                continue

            while True:
                zobrazit_seznam_ukolu_k_odstraneni(ukoly_data_smazat["ukoly"])

                ukol_k_odstraneni = cislo_ukolu_ke_zpracovani(ukoly_data_smazat["valid_IDs"], "odstranit")
                if isinstance(ukol_k_odstraneni, int):
                    break

                if pokracovat("ke smazani"):
                    continue

                # využití proměnné skip, abych se dostala zpět do hlavního menu:
                else:
                    skip = True
                    break

            if skip:
                continue

            potvrzeni_odstraneni = input(f"\nOpravdu chceš smazat úkol ID {ukol_k_odstraneni}? (a/n): ").strip().lower()
            if potvrzeni_odstraneni != "a":
                print("\nOdstranění zrušeno.")
                continue

            vystup_odstraneni = odstranit_ukol(conn, ukol_k_odstraneni)
            print(vystup_odstraneni)

        elif volba == "5":
            print("\nUkončuji program")
            break
        else:
            print("\nNeplatná volba")

if __name__ == "__main__":
    main()