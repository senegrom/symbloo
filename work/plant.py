"""plant.py FAULTS.json MACHINE COUNT TESTS..: plants each fault of this machine alone in a copy of the library and runs these tests (all, if none is named), four copies at once. The first one is no fault: what fails there fails anyway."""
import concurrent.futures, json, os, pathlib, shutil, subprocess, sys
faults = [['', '', '', 'nothing is planted']] + json.load(open(sys.argv[1], encoding='utf-8')); machine, count, tests = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
def one(i):
    file, old, new, what = faults[i]; here = pathlib.Path(f'copy{i}'); shutil.copytree('symbloo', here / 'symbloo'); shutil.copy('workspace.blood', here); shutil.copytree('tools', here / 'tools')
    if file:
        p = here / file; s = p.read_bytes().decode() if p.exists() else ''
        if s.count(old) != 1: return i, what, f'CANNOT BE PLANTED: {s.count(old)} times there', []
        p.write_bytes(s.replace(old, new).encode())
    try: r = subprocess.run(['blood', 'test', *tests], cwd=here, capture_output=True, text=True, errors='replace', timeout=2400, env=os.environ | {'BLOOD_TEST_TIMEOUT_MS': '120000'})
    except subprocess.TimeoutExpired: return i, what, 'noticed: the tests never end', []
    shutil.rmtree(here); lines = (r.stdout + r.stderr).split('\n')
    if not any('picked=' in l for l in lines): return i, what, 'DOES NOT COMPILE: ' + ' '.join(l.strip() for l in lines if 'rejected' in l or 'error' in l)[:300], []
    return i, what, '', [lines[j - 1].split(' (depth')[0].replace('symbloo.', '', 1).strip() for j, l in enumerate(lines) if 'fail cases=' in l]
mine = [i for i in range(len(faults)) if i % count == machine - 1]
with concurrent.futures.ThreadPoolExecutor(4) as pool, open(f'told-{machine}.txt', 'w', encoding='utf-8') as out:
    for i, what, why, names in pool.map(one, mine): print(json.dumps([i, what, why, names]), file=out, flush=True); print(i, what, why, len(names), flush=True)
