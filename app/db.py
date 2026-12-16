import os
import psycopg
from dotenv import load_dotenv
from app.loggingconfig import logger


load_dotenv()


def verbinden():
    try:
        return psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            connect_timeout=10,
            application_name="cbs_werkloosheid",
        )
    except psycopg.OperationalError:
        logger.exception("Verbinding met PostgreSQL mislukt")
        raise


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

    if not gegevens:
        logger.warning("Geen gegevens om op te slaan")
        return 0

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

    logger.info(
        "%s rijen opgeslagen in PostgreSQL",
        len(gegevens),
    )

    return len(gegevens)


def test_sql_injectie():
    kwaadaardige_input = "'; DROP TABLE werkloosheid; --"

    query = "SELECT * FROM werkloosheid WHERE geslacht = %s"

    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (kwaadaardige_input,))
            resultaat = cur.fetchall()

    logger.info("SQL-injectietest uitgevoerd.")
    logger.info("Aantal resultaten: %s", len(resultaat))


def controleer_data():
    query = """
        SELECT
            COUNT(*) AS totaal,

            COUNT(*) FILTER (
                WHERE werkloze_beroepsbevolking IS NULL
            ) AS ontbrekende_werkloosheid,

            COUNT(*) FILTER (
                WHERE werkloosheidspercentage IS NULL
            ) AS ontbrekende_percentages,

            (
                SELECT COUNT(*)
                FROM (
                    SELECT
                        periode,
                        geslacht,
                        leeftijd,
                        geboorteland_ouders,
                        herkomstland,
                        startkwalificatie
                    FROM werkloosheid
                    GROUP BY
                        periode,
                        geslacht,
                        leeftijd,
                        geboorteland_ouders,
                        herkomstland,
                        startkwalificatie
                    HAVING COUNT(*) > 1
                ) AS dubbele_records
            ) AS dubbele_combinaties,

            COUNT(*) FILTER (
                WHERE werkloze_beroepsbevolking < 0
            ) AS negatieve_werkloosheid,

            COUNT(*) FILTER (
                WHERE werkloosheidspercentage < 0
                   OR werkloosheidspercentage > 100
            ) AS ongeldige_percentages

        FROM werkloosheid;
    """

    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            resultaat = cur.fetchone()

    logger.info(
        "Datakwaliteit: totaal=%s, ontbrekende werkloosheid=%s, "
        "ontbrekende percentages=%s, dubbele combinaties=%s, "
        "negatieve werkloosheid=%s, ongeldige percentages=%s",
        *resultaat
    )

    return resultaat


def registreer_import(
    status,
    ruwe_rijen=0,
    gecombineerde_rijen=0,
    geldige_rijen=0,
    ongeldige_rijen=0,
    duur_seconden=0,
    foutmelding=None,
):
    query = """
        INSERT INTO import_log (
            gestart_op,
            afgerond_op,
            status,
            ruwe_rijen,
            gecombineerde_rijen,
            geldige_rijen,
            ongeldige_rijen,
            duur_seconden,
            foutmelding
        )
        VALUES (
            NOW() - (%s * INTERVAL '1 second'),
            NOW(),
            %s, %s, %s, %s, %s, %s, %s
        );
    """

    with verbinden() as conn:
        with conn.cursor() as cur:
            cur.execute(
                query,
                (
                    duur_seconden,
                    status,
                    ruwe_rijen,
                    gecombineerde_rijen,
                    geldige_rijen,
                    ongeldige_rijen,
                    duur_seconden,
                    foutmelding,
                ),
            )

    logger.info("Importgeschiedenis geregistreerd: %s", status)