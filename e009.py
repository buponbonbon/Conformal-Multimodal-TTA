"""Paired composition audit. Run from repository root with a fresh output path."""
from pathlib import Path
import csv
import numpy as np
from scipy.special import expit
from e006 import data, predict


def frozen(x, mask, params):
    mu, sd, models = params
    z = (x-mu)/sd
    logits = np.column_stack([z[:, j]@w+b for j,(w,b) in enumerate(models)])
    return expit((logits*mask).sum(1)/mask.sum(1))


def methods(x, mask, params, group):
    yield "frozen", frozen(x, mask, params)
    for name, p in zip(("bn","gate","graph"), predict(x, mask, params)):
        yield name,p
    # All calibration examples are complete. Apply the fixed index-group mask
    # to each before scoring. Same 160 peers as for the unmatched methods.
    matched = mask.copy()
    matched[:60] = mask[group[0]]
    yield "fixed_exact_style", frozen(x, matched, params)
    yield "matched_gate", predict(x, matched, params)[1]
    # Restrict adaptation to calibration and the 20 anchors with this mask.
    # Diagnostic only: deliberately changes effective batch size.
    selected = np.r_[np.arange(60),group]
    local = np.full(len(x),np.nan)
    local[selected] = predict(x[selected],matched[selected],params)[2]
    yield "isolated_graph", local


def run(seed):
    x,y,params,_ = data(seed)
    peers = np.random.default_rng(90000+seed).permutation(np.arange(100,260))
    for j in [0,1]:
        base = {}
        for rate in [0,20,50,80,100]:
            mask = np.ones((260,2),bool)
            mask[80:100,j] = False
            mask[peers[:rate*160//100],j] = False
            for label,idx in [('full',np.arange(60,80)),('missing',np.arange(80,100))]:
                for name,prob in methods(x,mask,params,idx):
                    scores = np.where(y[:60],1-prob[:60],prob[:60])
                    q = np.sort(scores)[54]
                    p = prob[idx]
                    assert np.isfinite(p).all() and np.isfinite(q)
                    s = np.column_stack([p,1-p])
                    pred = s<=q
                    p0,q0,c0 = base.setdefault((label,name),(p,q,pred))
                    flip = np.any(pred!=c0,axis=1).mean()
                    if name in ('frozen','fixed_exact_style','isolated_graph'):
                        assert flip==0 and q==q0 and np.array_equal(p,p0)
                    size = pred.sum(1)
                    yield (seed,j+1,label,name,rate,flip,np.abs(p-p0).mean(),
                           abs(q-q0),np.any((s<=q0)!=c0,axis=1).mean(),
                           pred[np.arange(len(idx)),y[idx]].mean(),size.mean(),(size==0).mean())


if __name__=='__main__':
    import pandas as pd
    columns = 'seed branch group method rate flip delta_p delta_q flip_fixed_q coverage size empty'.split()
    df = pd.DataFrame((row for seed in range(6001,6031) for row in run(seed)),columns=columns)
    assert len(df)==4200 and not df.duplicated(columns[:5]).any()
    out = Path('results/E009')
    out.mkdir(parents=True,exist_ok=False)
    df.to_csv(out/'raw.csv',index=False)
    keys = columns[1:4]
    df.groupby(keys+['rate'])[columns[5:]].mean().to_csv(out/'summary.csv',float_format='%.6f')
    boot = np.random.default_rng(91).integers(30,size=(5000,30))
    with (out/'effects.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(keys+['metric','mean','lo','hi'])
        for group,g in df.groupby(keys):
            a,b = [g[g.rate==rate].set_index('seed').sort_index() for rate in (0,100)]
            assert a.index.equals(b.index) and len(a)==30
            for col in columns[5:]:
                v = (b[col]-a[col]).to_numpy()
                writer.writerow([*group,col,v.mean(),*np.quantile(v[boot].mean(1),[.025,.975])])
