from app.db import verbinden

try:
    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_database();")
            resultaat = cur.fetchone()

    print("Databaseverbinding gelukt!")
    print(f"Gebruiker: {resultaat[0]}")
    print(f"Database: {resultaat[1]}")

except Exception as e:
    print(f"Databaseverbinding mislukt: {e}")
