"""Post-review regression. These children only write to stdout."""
import subprocess
import sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('Run without -O')
base=Path(__file__).resolve().parent
for task in ('robust.py 262','robust.py 263','robust.py 264','webtest.py 265','webtest.py 266','finalcheck.py'):
    script,*args=task.split()
    subprocess.run([sys.executable,str(base/script),*args],check=True)
print('PASS 6 regression suites')
