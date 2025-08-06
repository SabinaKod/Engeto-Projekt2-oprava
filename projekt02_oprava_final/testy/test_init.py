import mysql.connector

def create_test_tables():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1111",
        database="task_manager_test"
    )
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS ukoly")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ukoly (
        UkolID INT PRIMARY KEY AUTO_INCREMENT,
        Nazev VARCHAR(50) NOT NULL,
        Popis VARCHAR(50) NOT NULL,
        Stav ENUM('Nezahájeno', 'Hotovo', 'Probíhá') NOT NULL DEFAULT 'Nezahájeno',
        Vytvoreno DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    cursor.close()
    conn.close()
    print("Testovací tabulky byly vytvořeny.")


if __name__ == "__main__":
    create_test_tables()