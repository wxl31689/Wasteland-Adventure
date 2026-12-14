# Apply the reviewed geometry to the matching courtyard using UE editor APIs.
from pathlib import Path
import json
import hashlib
import runpy
import unreal as u

project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
out=project/'Saved'/'Verification'/'GateStudy'/'Interior'
base=project/'Content'/'BenRenZaiChang'/'GateStudy'/'Lvl_RongpuRain.umap'
backup=out/'ExteriorBackup.umap'
assert base.is_file() and backup.is_file()
assert hashlib.sha256(base.read_bytes()).hexdigest()==hashlib.sha256(backup.read_bytes()).hexdigest()
result=json.loads((out/'WardReview.json').read_text())
assert result['scene']=='WardReview' and result['error'] is None and len(result['visited'])==71
assert len(result['shots'])==19 and all((out/n).is_file() for n in result['shots'])
assert u.EditorAssetLibrary.does_asset_exist('/Game/BenRenZaiChang/GateStudy/Lvl_WardReview')
runpy.run_path(str(Path(__file__).with_name('Build.py')),init_globals={'APPLY_REVIEW':True})
