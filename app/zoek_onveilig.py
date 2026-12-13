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


def zoek_geslacht(geslacht):
    conn = verbinden()
    cur = conn.cursor()
    query = "SELECT periode, geslacht, werkloze_beroepsbevolking FROM werkloosheid WHERE geslacht = '" + geslacht + "';"
    cur.execute(query)
    for rij in cur.fetchall():
        print(rij)
    conn.close()


if __name__ == "__main__":
    invoer = input("Geslacht: ")
    zoek_geslacht(invoer)