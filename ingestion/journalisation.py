"""Configuration commune de la journalisation."""

from __future__ import annotations

import logging


def configurer_journalisation(niveau: int = logging.INFO) -> None:
    """Initialise une configuration simple et lisible pour les logs."""

    logging.basicConfig(
        level=niveau,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
