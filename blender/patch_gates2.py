"""主校门, east half: what stops a walker instead of the OSM outline (make_place.py reads one building per file; everything else is in patch_gates.py)"""
import runpy as _gyr,os as _gyo
_gyd=_gyr.run_path(_gyo.path.join(_gyo.path.dirname(_gyo.path.abspath(__file__)),'patch_gates.py'))
SOLIDS_FOR=1128051496
SOLIDS=_gyd['SOLIDS_E']
