
from fastapi import FastAPI, HTTPException, Query
from psycopg import Error

from app.db import verbinden


app = FastAPI(
    title="CBS Werkloosheid API",
    description=(
        "API voor CBS-werkloosheidsgegevens. "
        "Bevat statistieken, trends en filtermogelijkheden."
    ),
    version="1.0.0",
)

FILTERS = {
    "geslacht": "geslacht",
    "leeftijd": "leeftijd",
    "herkomstland": "herkomstland",
    "geboorteland_ouders": "geboorteland_ouders",
    "startkwalificatie": "startkwalificatie",
}

FILTER_LABELS = {
    "geslacht": {
        "T001038": "Totaal mannen en vrouwen",
        "3000": "Mannen",
        "4000": "Vrouwen",
    },
    "leeftijd": {
        "52052": "15 tot 75 jaar",
        "53050": "15 tot 25 jaar",
        "53310": "25 tot 45 jaar",
        "53500": "25 tot 35 jaar",
        "53700": "35 tot 45 jaar",
        "53800": "45 tot 55 jaar",
        "53825": "45 tot 75 jaar",
        "53900": "55 tot 65 jaar",
        "53925": "65 tot 75 jaar",
    },
    "herkomstland": {
        "T001040": "Totaal",
        "1012600": "Nederland",
        "H007933": "Europa (exclusief Nederland)",
        "H008859": "Buiten Europa",
        "2012659": "Onbekend herkomstland",
    },
    "geboorteland_ouders": {
        "T001638": "Totaal",
        "A051735": "Geboren in Nederland",
        "A051760": "Geboren in NL, ouders in NL",
        "A051742": "Geboren in NL, ouder(s) buiten NL",
        "A051736": "Geboren buiten Nederland",
        "G000003": "Geboorteland onbekend",
    },
    "startkwalificatie": {
        "T001068": "Totaal",
        "2020253": "Met startkwalificatie",
        "2020254": "Zonder startkwalificatie",
        "2020255": "Startkwalificatie onbekend",
    },
}


def bouw_filters(
    geslacht=None,
    leeftijd=None,
    herkomstland=None,
    geboorteland_ouders=None,
    startkwalificatie=None,
    periode_type=None,
):
    voorwaarden = []
    parameters = []

    waarden = {
        "geslacht": geslacht,
        "leeftijd": leeftijd,
        "herkomstland": herkomstland,
        "geboorteland_ouders": geboorteland_ouders,
        "startkwalificatie": startkwalificatie,
    }

    for naam, waarde in waarden.items():
        if waarde is not None:
            kolom = FILTERS[naam]
            voorwaarden.append(f"{kolom} = %s")
            parameters.append(waarde)

    if periode_type == "week":
        voorwaarden.append("periode ~ %s")
        parameters.append(r"^[0-9]{4}KW[0-9]{2}$")

    elif periode_type == "jaar":
        voorwaarden.append("periode ~ %s")
        parameters.append(r"^[0-9]{4}JJ00$")

    where = ""

    if voorwaarden:
        where = " WHERE " + " AND ".join(voorwaarden)

    return where, parameters


def database_query(query, parameters=()):
    try:
        with verbinden() as conn:
            with conn.cursor() as cur:
                cur.execute(query, parameters)
                return cur.fetchall()

    except Error as fout:
        print(f"Databasefout in API: {fout!r}")

        raise HTTPException(
            status_code=503,
            detail="De database is momenteel niet beschikbaar.",
        ) from fout


@app.get("/")
def status():
    return {
        "naam": "CBS Werkloosheid API",
        "status": "online",
        "documentatie": "/docs",
    }


@app.get("/api/statistieken")
def statistieken():
    query = """
        SELECT
            COUNT(*) AS totaal,
            COUNT(*) FILTER (
                WHERE werkloze_beroepsbevolking IS NULL
            ) AS ontbrekende_werkloosheid,
            COUNT(*) FILTER (
                WHERE werkloosheidspercentage IS NULL
            ) AS ontbrekende_percentages,
            COUNT(*) FILTER (
                WHERE werkloosheidspercentage < 0
                   OR werkloosheidspercentage > 100
            ) AS ongeldige_percentages,
            COUNT(*) FILTER (
                WHERE werkloze_beroepsbevolking < 0
            ) AS negatieve_werkloosheid
        FROM werkloosheid;
    """

    resultaat = database_query(query)[0]

    return {
        "totaal": resultaat[0],
        "ontbrekende_werkloosheid": resultaat[1],
        "ontbrekende_percentages": resultaat[2],
        "ongeldige_percentages": resultaat[3],
        "negatieve_werkloosheid": resultaat[4],
    }


@app.get("/api/filters")
def beschikbare_filters():
    resultaat = {}

    for naam, kolom in FILTERS.items():
        query = f"""
            SELECT DISTINCT {kolom}
            FROM werkloosheid
            ORDER BY {kolom};
        """

        rijen = database_query(query)

        resultaat[naam] = [
            {
                "code": rij[0],
                "label": FILTER_LABELS[naam].get(
                    rij[0],
                    rij[0],
                ),
            }
            for rij in rijen
        ]

    resultaat["periode_type"] = ["week", "jaar"]

    return resultaat


@app.get("/api/werkloosheid")
def werkloosheid(
    geslacht: str | None = None,
    leeftijd: str | None = None,
    herkomstland: str | None = None,
    geboorteland_ouders: str | None = None,
    startkwalificatie: str | None = None,
    periode_type: str | None = Query(
        default=None,
        pattern="^(week|jaar)$",
    ),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    where, parameters = bouw_filters(
        geslacht,
        leeftijd,
        herkomstland,
        geboorteland_ouders,
        startkwalificatie,
        periode_type,
    )

    query = f"""
        SELECT
            periode,
            geslacht,
            leeftijd,
            geboorteland_ouders,
            herkomstland,
            startkwalificatie,
            werkloze_beroepsbevolking,
            werkloosheidspercentage
        FROM werkloosheid
        {where}
        ORDER BY
            substring(periode FROM 1 FOR 4)::integer DESC,
            CASE
                WHEN periode LIKE '%%KW%%' THEN 1
                ELSE 2
            END,
            substring(periode FROM 7 FOR 2)::integer DESC
        LIMIT %s OFFSET %s;
    """

    rijen = database_query(
        query,
        parameters + [limit, offset],
    )

    count_query = f"""
        SELECT COUNT(*)
        FROM werkloosheid
        {where};
    """

    totaal = database_query(count_query, parameters)[0][0]

    kolommen = [
        "periode",
        "geslacht",
        "leeftijd",
        "geboorteland_ouders",
        "herkomstland",
        "startkwalificatie",
        "werkloze_beroepsbevolking",
        "werkloosheidspercentage",
    ]

    return {
        "totaal": totaal,
        "limit": limit,
        "offset": offset,
        "resultaten": [
            dict(zip(kolommen, rij))
            for rij in rijen
        ],
    }


@app.get("/api/trends")
def trends(
    periode_type: str = Query(
        default="week",
        pattern="^(week|jaar)$",
    ),
    geslacht: str | None = None,
    leeftijd: str | None = None,
    herkomstland: str | None = None,
    geboorteland_ouders: str | None = None,
    startkwalificatie: str | None = None,
):
    standaard_filters = {
        "geslacht": "T001038",
        "leeftijd": "52052",
        "herkomstland": "T001040",
        "geboorteland_ouders": "T001638",
        "startkwalificatie": "T001068",
    }

    waarden = {
        "geslacht": geslacht,
        "leeftijd": leeftijd,
        "herkomstland": herkomstland,
        "geboorteland_ouders": geboorteland_ouders,
        "startkwalificatie": startkwalificatie,
    }

    for naam, standaardwaarde in standaard_filters.items():
        if waarden[naam] is None:
            waarden[naam] = standaardwaarde

    where, parameters = bouw_filters(
        waarden["geslacht"],
        waarden["leeftijd"],
        waarden["herkomstland"],
        waarden["geboorteland_ouders"],
        waarden["startkwalificatie"],
        periode_type,
    )

    query = f"""
        SELECT
            periode,
            AVG(werkloosheidspercentage) AS gemiddeld_percentage,
            COUNT(werkloosheidspercentage) AS aantal_waarnemingen
        FROM werkloosheid
        {where}
        GROUP BY periode
        ORDER BY
            substring(periode FROM 1 FOR 4)::integer ASC,
            substring(periode FROM 7 FOR 2)::integer ASC;
    """

    rijen = database_query(query, parameters)

    return {
        "periode_type": periode_type,
        "resultaten": [
            {
                "periode": rij[0],
                "werkloosheidspercentage": (
                    float(rij[1]) if rij[1] is not None else None
                ),
                "aantal_waarnemingen": rij[2],
            }
            for rij in rijen
        ],
    }


@app.get("/api/importgeschiedenis")
def importgeschiedenis(
    limit: int = Query(default=10, ge=1, le=100),
):
    query = """
        SELECT
            gestart_op,
            afgerond_op,
            status,
            ruwe_rijen,
            gecombineerde_rijen,
            geldige_rijen,
            ongeldige_rijen,
            duur_seconden,
            foutmelding
        FROM import_log
        ORDER BY gestart_op DESC
        LIMIT %s;
    """

    rijen = database_query(query, (limit,))

    kolommen = [
        "gestart_op",
        "afgerond_op",
        "status",
        "ruwe_rijen",
        "gecombineerde_rijen",
        "geldige_rijen",
        "ongeldige_rijen",
        "duur_seconden",
        "foutmelding",
    ]

    return {
        "aantal": len(rijen),
        "importgeschiedenis": [
            dict(zip(kolommen, rij))
            for rij in rijen
        ],
    }


@app.get("/api/importstatistieken")
def importstatistieken():
    query = """
        SELECT
            COUNT(*) AS totaal_imports,
            COUNT(*) FILTER (
                WHERE status = 'succesvol'
            ) AS succesvolle_imports,
            COUNT(*) FILTER (
                WHERE status IS DISTINCT FROM 'succesvol'
            ) AS mislukte_imports,
            COALESCE(AVG(duur_seconden), 0) AS gemiddelde_duur,
            COALESCE(SUM(geldige_rijen), 0) AS totaal_verwerkte_rijen
        FROM import_log;
    """

    resultaat = database_query(query)[0]

    return {
        "totaal_imports": resultaat[0],
        "succesvolle_imports": resultaat[1],
        "mislukte_imports": resultaat[2],
        "gemiddelde_duur_seconden": round(float(resultaat[3]), 2),
        "totaal_verwerkte_rijen": resultaat[4],
    }


@app.get("/api/importfouten")
def importfouten(
    limit: int = Query(default=10, ge=1, le=100),
):
    query = """
        SELECT
            gestart_op,
            afgerond_op,
            status,
            foutmelding,
            duur_seconden
        FROM import_log
        WHERE status IS DISTINCT FROM 'succesvol'
        ORDER BY gestart_op DESC
        LIMIT %s;
    """

    rijen = database_query(query, (limit,))

    kolommen = [
        "gestart_op",
        "afgerond_op",
        "status",
        "foutmelding",
        "duur_seconden",
    ]

    return {
        "aantal": len(rijen),
        "importfouten": [
            dict(zip(kolommen, rij))
            for rij in rijen
        ],
    }
