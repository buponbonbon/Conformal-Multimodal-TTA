import csv
from pathlib import Path
import numpy as np
from audit_controls import contrasts, prefix, HASH
from audit_rank import solve
from prune_controls import prune

out = Path("results/E018")
out.mkdir()
with (out/"grid.csv").open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["dataset","k","r","ordered","optimal","status"])
    for key in HASH:
        w,m = contrasts(key)
        for k in range(1,11):
            for r in range(min(k,2)+1):
                try:
                    opt = solve(w,m,k,r)
                except RuntimeError as exc:
                    writer.writerow([key,k,r,None,None,str(exc)])
                    continue
                if opt is None:
                    writer.writerow([key,k,r,None,None,"infeasible"])
                    continue
                union = np.logical_or.reduce([prefix(a[None,:],np.array([b]),k,r,a) for a,b in zip(w,m)])
                idx = np.flatnonzero(union)
                risk = (w[:,idx]/m[:,None]).max(0)
                cost = prune(w,m,k,r,union,idx[np.argsort(risk,kind="stable")])
                assert cost >= opt
                writer.writerow([key,k,r,cost,opt,"ok"])
                f.flush()
