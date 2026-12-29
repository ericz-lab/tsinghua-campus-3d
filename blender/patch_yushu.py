"""玉树园: what stops a walker instead of the OSM outline (make_place.py reads one building per file; everything else is in patch_zhilan_yushu.py)"""
import runpy as _yr,os as _yo
_yd=_yr.run_path(_yo.path.join(_yo.path.dirname(_yo.path.abspath(__file__)),'patch_zhilan_yushu.py'))
SOLIDS_FOR=226936600
SOLIDS=[_yd['_zL']('yushu',s) for s in _yd['zy_solids']('yushu')]
