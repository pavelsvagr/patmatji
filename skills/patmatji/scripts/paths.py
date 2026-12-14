"""Společné cesty. Stažená data žijí mimo skill, aby přežila jeho aktualizaci."""
import os
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("PATMATJI_HOME") or Path.home() / ".patmatji")
TEMPLATES_JSON = SKILL / "templates.json"
