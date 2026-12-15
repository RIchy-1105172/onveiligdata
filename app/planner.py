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

    resultaat = subprocess.run(  # nosec B603 - vaste argumenten, geen shell
        [sys.executable, "-m", "app.dataophalen"],
        check=False,
    )

    if resultaat.returncode == 0:
        logger.info("CBS-import succesvol afgerond")
    else:
        logger.error(
            "CBS-import mislukt met exitcode %s",
            resultaat.returncode,
        )


def main():
    logger.info("CBS-planner gestart")
    voer_import_uit()

    while True:
        gepland = volgende_run()
        wachttijd = (gepland - datetime.now(timezone.utc)).total_seconds()

        logger.info(
            "Volgende CBS-import gepland op %s UTC",
            gepland.isoformat(),
        )

        wachttijd = (
                gepland - datetime.now(timezone.utc)
        ).total_seconds()

        time.sleep(max(wachttijd, 0))
        voer_import_uit()


if __name__ == "__main__":
    main()
