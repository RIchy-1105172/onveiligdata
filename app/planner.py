import subprocess  # nosec B404 - start alleen een vast Python-proces
import sys
import time
from datetime import datetime, timedelta, timezone

from app.loggingconfig import logger


DAGELIJKS_UUR = 5


def volgende_run():
    nu = datetime.now(timezone.utc)

    gepland = nu.replace(
        hour=DAGELIJKS_UUR,
        minute=0,
        second=0,
        microsecond=0,
    )

    if gepland <= nu:
        gepland += timedelta(days=1)

    return gepland



def voer_import_uit():
    logger.info("Geplande CBS-import wordt gestart")

    try:
        resultaat = subprocess.run(
            [sys.executable, "-m", "app.dataophalen"],
            check=False,
            timeout=3600,
        )

        if resultaat.returncode == 0:
            logger.info("CBS-import succesvol afgerond")
        else:
            logger.error(
                "CBS-import mislukt met exitcode %s",
                resultaat.returncode,
            )

    except subprocess.TimeoutExpired:
        logger.error("CBS-import afgebroken: maximale duur van 1 uur bereikt")

    except Exception:
        logger.exception("Onverwachte fout tijdens het starten van de CBS-import")



def main():
    logger.info("CBS-planner gestart")
    voer_import_uit()

    while True:
        gepland = volgende_run()
        wachttijd = (
            gepland - datetime.now(timezone.utc)
        ).total_seconds()

        logger.info(
            "Volgende CBS-import gepland op %s UTC",
            gepland.isoformat(),
        )

        time.sleep(max(wachttijd, 0))
        voer_import_uit()



if __name__ == "__main__":
    main()
