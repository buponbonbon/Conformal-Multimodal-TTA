"""E016, exploratory analysis of patient-level aggregation. No images or identifiers exported."""
import hashlib
import sys
from pathlib import Path
import json

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def read(name, digest):
    path = Path(sys.argv[1]) / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("unexpected metadata version")
    data = pd.read_csv(path)
    assert data.patient_id.notna().all() and data.target.isin([0, 1]).all()
    return data


def score(train, test):
    features = ColumnTransformer([
        ("age", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), ["age_approx"]),
        ("category", OneHotEncoder(handle_unknown="ignore"), ["sex", "anatom_site_general_challenge"])])
    model = make_pipeline(features, LogisticRegression(C=1, max_iter=1000))
    model.fit(train, train.target)
    return model.predict_proba(test)[:, 1]


def aggregate(data, prob):
    hazard = -np.log1p(-np.clip(prob, 1e-12, 1-1e-12))
    stats = data.assign(h=hazard).groupby("patient_id").agg(
        n=("h","size"), total=("h","sum"), peak=("h","max"), y=("target","max"))
    return stats.assign(log_n=np.log(stats.n), noisy=np.log(stats.total),
                        mean=np.log(stats.total/stats.n), maximum=np.log(stats.peak))


def loss(p,y):
    p = np.clip(p, 1e-12, 1-1e-12)
    return -y*np.log(p)-(1-y)*np.log1p(-p)


train = read("train_set.csv", "5d6b3663dc776ad145c2241664f2cf102517e65fa42e4aff0a35207ded562914")
test = read("val_set.csv", "e76b28d0e9cfc7d261552c5b8f248d2bdb343f268e4b728f04c1495eef3c4ade")
assert set(train.patient_id).isdisjoint(test.patient_id)
assert set(train.image_name).isdisjoint(test.image_name)
labels = train.groupby("patient_id").target.max()
oof = np.full(len(train), np.nan)
for tr, hold in StratifiedKFold(5, shuffle=True, random_state=16001).split(labels.index, labels):
    held = train.patient_id.isin(labels.index[hold])
    oof[held] = score(train[~held], train[held])
assert np.isfinite(oof).all()
fit = aggregate(train,oof)
val = aggregate(test,score(train,test))
pred = {"raw_noisy": -np.expm1(-val.total.to_numpy())}
coefs = {}
for key,features in dict(noisy=["noisy"], count_adjusted=["noisy","log_n"],
                         max=["maximum"],mean=["mean"],count_only=["log_n"],
                         max_count=["maximum","log_n"]).items():
    meta = LogisticRegression(max_iter=1000,C=1)
    meta.fit(fit[features],fit.y)
    pred[key] = meta.predict_proba(val[features])[:,1]
    coefs[key] = dict(zip(features,meta.coef_[0].tolist()))

y = val.y.to_numpy()
errors = {k:loss(v,y) for k,v in pred.items()}
idx = np.random.default_rng(16002).integers(len(y),size=(5000,len(y)))
stats = {}
for key,e in errors.items():
    gain = e-errors["count_adjusted"]
    stats[key] = dict(logloss=float(e.mean()),brier=float(np.mean((pred[key]-y)**2)),
                      gain=float(gain.mean()),ci=np.quantile(gain[idx].mean(axis=1),[.025,.975]).tolist())
primary = stats["noisy"]
report = dict(train_patients=len(fit),train_positive=int(fit.y.sum()),test_patients=len(val),
              test_positive=int(y.sum()),metrics=stats,coefs=coefs,
              passed=primary["gain"]>=.005 and primary["ci"][0]>0,
              versions=[sys.version.split()[0],np.__version__,pd.__version__,sklearn.__version__])
out = Path(__file__).parent / "E016"
out.mkdir(exist_ok=False)
(out/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
