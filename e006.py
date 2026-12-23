"""Development audit of availability masks and source calibration masking."""
import csv
from pathlib import Path
import numpy as np
from scipy.special import expit
from pilot import auroc, fit_ridge_logreg, transductive_laplacian


def data(seed):
    # Preserve pilot R5 draws, including its unused target calibration batch.
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(2, 12))
    w /= np.linalg.norm(w, axis=1, keepdims=True)

    target_noise = []
    def draw(n, target=False):
        y = (rng.random(n) < .5).astype(int)
        s = (2*y-1)[:, None]
        first = s*(1.05*w[0]) + (.5 if target else 0) + rng.normal(0, 1 if target else .95, (n,12))
        if target:
            noise = rng.normal(0, .01, (n,12))
            target_noise.append(noise)
            second = s*w[1] + 95*noise
        else:
            second = s*w[1] + rng.normal(0, .95, (n,12))
        return np.stack([first, second], axis=1), y

    train, labels = draw(300)
    mu, sd = train.mean(0), train.std(0)+1e-6
    models = [fit_ridge_logreg(z, labels) for z in ((train-mu)/sd).transpose(1,0,2)]
    draw(60, True)
    test, yt = draw(200, True)
    cal, yc = draw(60)
    return np.concatenate([cal,test]), np.r_[yc,yt],  (mu,sd,models), target_noise[-1]


def predict(x, available, params):
    mu, sd, models = params
    logits = np.zeros(available.shape)
    rel = np.zeros_like(logits)
    features = np.zeros_like(x)
    for j, (w,b) in enumerate(models):
        keep = available[:,j]
        if not keep.any():
            continue
        v = x[keep,j]
        z = (v-mu[j])/sd[j]
        variance = z.var(0).mean()
        energy = (z*z).mean(1)
        rel[keep,j] = (variance >= .05)/(1+np.maximum(energy-1,0)+max(variance-1,0))
        features[keep,j] = (v-v.mean(0))/(v.std(0)+1e-6)
        logits[keep,j] = features[keep,j]@w+b
    weight = rel/(rel.sum(1,keepdims=True)+1e-9)
    gate = (weight*logits).sum(1)
    graph = np.zeros(len(gate))
    valid = available.any(1)
    if valid.any():
        geometry = features[valid]*np.sqrt(weight[valid].mean(0))[None,:,None]
        graph[valid] = transductive_laplacian(geometry.reshape(valid.sum(),-1),gate[valid])
    mean = logits.sum(1)/available.sum(1).clip(min=1)
    return expit(np.stack([mean, gate, graph]))


def sets(p, yc, available):
    scores = np.where(yc, 1-p[:len(yc)], p[:len(yc)])
    k = int(np.ceil((len(yc)+1)*.9))
    q = np.sort(scores)[k-1] if k <= len(yc) else np.inf
    result = np.column_stack([p,1-p]) <= q
    result[~available.any(1)] = True  # abstain with the full set
    return result


def run():
    ref = {}
    with open('paired.csv') as f:
        for row in csv.DictReader(f):
            if row['regime'].startswith('R5') and row['calibration']=='source':
                ref[int(row['seed']), row['method']] = [float(row[k]) for k in ('auc','coverage','size','empty')]
    for seed in range(6001,6031):
        x,y,params,original = data(seed)
        rng = np.random.default_rng(seed+90000)
        noise = rng.normal(0,.01,x.shape)
        noise[60:,1] = original
        order = rng.permutation(260)
        # Fixed MCAR subsets shared across methods and branches.
        half = np.r_[rng.permutation(60)<30, rng.permutation(200)<100]
        for case,j,rate in [('full',0,0),('R5',1,1),('reverse',0,1),
                            ('half2',1,.5),('half1',0,.5),('none',None,1)]:
            for cell in 'ABCD':
                mask = np.ones((260,2),bool)
                missing = half.copy() if rate==.5 else np.full(260,bool(rate))
                if cell in 'AB':
                    missing[:60] = False
                mask[missing, slice(None) if j is None else j] = False
                obs = np.where(mask[:,:,None], x, noise)
                use = mask if cell in 'BD' else np.ones_like(mask)
                probs = predict(obs,use,params)
                if seed==6001:
                    perm = predict(obs[order],use[order],params)
                    np.testing.assert_allclose(perm,probs[:,order],atol=1e-8)
                    if cell in 'BD':
                        changed = np.where(mask[:,:,None],obs,999.)
                        np.testing.assert_allclose(predict(changed,use,params),probs)
                if cell=='D' and case in ('R5','reverse'):
                    v = x[:,1-j]
                    w,b = params[2][1-j]
                    single = expit(((v-v.mean(0))/(v.std(0)+1e-6))@w+b)
                    np.testing.assert_allclose(probs[1],single,atol=1e-6,rtol=0)
                for method,p in zip(('mean','gate','graph'),probs):
                    pred = sets(p,y[:60],use)
                    if case=='none' and cell in 'BD':
                        assert pred[60:].all()
                    groups = {'all':np.arange(60,260)}
                    if rate==.5:
                        for key,flag in [('missing',True),('complete',False)]:
                            groups[key] = np.flatnonzero(missing[60:]==flag)+60
                    for group,ix in groups.items():
                        size = pred[ix].sum(1)
                        stats = [auroc(y[ix],p[ix]),pred[ix,y[ix]].mean(),size.mean(),(size==0).mean()]
                        if case=='R5' and cell=='A':
                            np.testing.assert_allclose(stats,ref[seed,method],atol=1e-9)
                        yield [seed,case,cell,method,group,*stats]


if __name__=='__main__':
    assert sets(np.arange(60)/60,np.zeros(60),np.ones((60,2),bool))[:,0].sum()==55
    rows = list(run())
    assert len(rows)==3600
    path = Path('results/E007')
    path.mkdir(parents=True, exist_ok=False)
    metrics = ['auc','coverage','size','empty']
    with (path/'raw.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','case','cell','method','group',*metrics])
        writer.writerows(rows)
    groups = {}
    for row in rows:
        groups.setdefault(tuple(row[1:5]),[]).append(row[5:])
    with (path/'summary.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['case','cell','method','group',*metrics])
        for key,vals in groups.items():
            assert len(vals)==30
            writer.writerow([*key,*np.mean(vals,axis=0).round(6)])
