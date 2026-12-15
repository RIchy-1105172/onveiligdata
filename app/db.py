import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def verbinden():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def opslaan(rijen):
    gegevens = [
        (
            rij.periode,
            rij.geslacht,
            rij.leeftijd,
            rij.geboorteland_ouders,
            rij.herkomstland,
            rij.startkwalificatie,
            rij.werkloze_beroepsbevolking,
            rij.werkloosheidspercentage,
        )
        for rij in rijen
    ]


    query = """
        INSERT INTO werkloosheid (
            periode,
            geslacht,
            leeftijd,
            geboorteland_ouders,
            herkomstland,
            startkwalificatie,
            werkloze_beroepsbevolking,
            werkloosheidspercentage
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (
            periode,
            geslacht,
            leeftijd,
            geboorteland_ouders,
            herkomstland,
            startkwalificatie
        )
        DO UPDATE SET
            werkloze_beroepsbevolking = EXCLUDED.werkloze_beroepsbevolking,
            werkloosheidspercentage = EXCLUDED.werkloosheidspercentage;
    """

    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, gegevens)

    print(f"{len(gegevens)} rijen opgeslagen in PostgreSQL")

def test_sql_injectie():
    kwaadaardige_input = "'; DROP TABLE werkloosheid; --"

    query = "SELECT * FROM werkloosheid WHERE geslacht = %s"

    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (kwaadaardige_input,))
            resultaat = cur.fetchall()

    print("SQL-injectietest uitgevoerd.")
    print("Aantal resultaten:", len(resultaat))
