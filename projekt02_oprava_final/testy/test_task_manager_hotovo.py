import mysql.connector
import pytest
from test_init import create_test_tables
from task_manager_hotovo import pridat_ukol, aktualizovat_ukol, odstranit_ukol

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    create_test_tables()
    yield

@pytest.fixture(scope="module")
def pripojeni_db():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1111",
        database="task_manager_test"
    )
    yield conn

@pytest.fixture(autouse=True)
def vycisti_ukoly(pripojeni_db):
    cursor = pripojeni_db.cursor()
    cursor.execute("DELETE FROM ukoly")
    pripojeni_db.commit()
    cursor.close()

# pozitivní test funkce přidat úkol:
def test_pridani_pozitivni(pripojeni_db):
    potvrzeni, ukol_ID = pridat_ukol(pripojeni_db, "Testovaci nazev", "Testovaci popis")
    assert "úspěšně přidán" in potvrzeni

# negativní test funkce přidat úkol - přidám prázdný název / popis:
@pytest.mark.parametrize(
    "nazev,popis",
    [
        ("", "popis"),
        ("nazev", ""),
    ],
    ids=["prázdný název", "prázdný popis"]
)
def test_pridat_ukol_negativni(pripojeni_db, nazev, popis):
    with pytest.raises(ValueError):
        pridat_ukol(pripojeni_db, nazev, popis)

# pozitivní test funkce aktualizovat úkol:
def test_aktualizace_pozitivni(pripojeni_db):
    msg, ukol_id = pridat_ukol(pripojeni_db, "Testovaci nazev", "Testovaci popis")
    potvrzeni = aktualizovat_ukol(pripojeni_db, ukol_id, "Hotovo")
    assert "změněn na stav Hotovo" in potvrzeni

    cursor = pripojeni_db.cursor()
    cursor.execute("SELECT Stav FROM ukoly WHERE UkolID=%s", (ukol_id,))
    stav = cursor.fetchone()[0]
    cursor.close()
    assert stav == "Hotovo"

# negativní test funkce aktualizovat úkol - zadám neexistující ID úkolu:
def test_aktualizace_negativni(pripojeni_db):
    with pytest.raises(Exception):
        aktualizovat_ukol(pripojeni_db, 100000, "Hotovo")

# pozitivní test funkce odstranit úkol:
def test_odstraneni_pozitivni(pripojeni_db):
    msg, ukol_id = pridat_ukol(pripojeni_db, "Testovaci nazev", "Testovaci popis")
    potvrzeni = odstranit_ukol(pripojeni_db, ukol_id)
    assert "úspěšně odstraněn" in potvrzeni
    cursor = pripojeni_db.cursor()
    cursor.execute("SELECT COUNT(*) FROM ukoly WHERE UkolID=%s", (ukol_id,))
    assert cursor.fetchone()[0] == 0

# negativní test funkce odstranit úkol - zadám neexistující ID úkolu´:
def test_odstraneni_negativni(pripojeni_db):
    with pytest.raises(Exception):
        odstranit_ukol(pripojeni_db, 1000000)