"""
Composite engineering database.

Each domain owns its own module; this `__init__` assembles the flat DB
dict that the rest of the package consumes.  Tornado / break-even tools
mutate leaves of this dict, so order of keys is stable.
"""

from backend.space_dc.db.llm_models import LLM_MODELS
from backend.space_dc.db.orbits     import ORBITS
from backend.space_dc.db.launchers  import LAUNCHERS
from backend.space_dc.db.compute    import IT_COMPONENTS
from backend.space_dc.db.cooling    import COOLING_LOOP, RADIATOR
from backend.space_dc.db.power      import POWER_CHAIN
from backend.space_dc.db.shielding  import SHIELDING
from backend.space_dc.db.structure  import STRUCTURE
from backend.space_dc.db.adcs       import ADCS
from backend.space_dc.db.avionics   import AVIONICS
from backend.space_dc.db.comm       import COMM
from backend.space_dc.db.propulsion import PROPULSION
from backend.space_dc.db.anomalies  import ANOMALIES
from backend.space_dc.db.economics  import ECONOMICS
from backend.space_dc.db.synergies  import SYNERGIES

DB = {
    "llm_models":    LLM_MODELS,
    "orbits":        ORBITS,
    "launchers":     LAUNCHERS,
    "it_components": IT_COMPONENTS,
    "cooling_loop":  COOLING_LOOP,
    "radiator":      RADIATOR,
    "power_chain":   POWER_CHAIN,
    "shielding":     SHIELDING,
    "structure":     STRUCTURE,
    "adcs":          ADCS,
    "avionics":      AVIONICS,
    "comm":          COMM,
    "propulsion":    PROPULSION,
    "anomalies":     ANOMALIES,
    "economics":     ECONOMICS,
    "synergies":     SYNERGIES,
}

__all__ = ["DB"]
