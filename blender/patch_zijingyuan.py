"""紫荆园: what stops a walker instead of the OSM outline (make_place.py reads one building per file; everything else is in patch_taoli_zijing.py)"""
import runpy as _yr,os as _yo
_yd=_yr.run_path(_yo.path.join(R,'blender','patch_taoli_zijing.py') if 'HOLES' in globals() else _yo.path.join(_yo.path.dirname(_yo.path.abspath(__file__)),'patch_taoli_zijing.py'))
SOLIDS_FOR=79696970
SOLIDS=_yd['tz_solids']('zj')
