CREATE TABLE IF NOT EXISTS werkloosheid (
    periode VARCHAR(20) NOT NULL,
    geslacht VARCHAR(20) NOT NULL,
    leeftijd VARCHAR(20) NOT NULL,
    geboorteland_ouders VARCHAR(20) NOT NULL,
    herkomstland VARCHAR(20) NOT NULL,
    startkwalificatie VARCHAR(20) NOT NULL,
    werkloze_beroepsbevolking BIGINT,
    werkloosheidspercentage NUMERIC(4,1),

    PRIMARY KEY (
        periode,
        geslacht,
        leeftijd,
        geboorteland_ouders,
        herkomstland,
        startkwalificatie
    )
);