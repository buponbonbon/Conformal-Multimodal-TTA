"""E008. Read local metadata only. Print aggregate counts, never identifiers."""
import sys
from hashlib import sha256
from pathlib import Path
import pandas as pd

root = Path(sys.argv[1])
def read(name):
    path = root / (name + ".csv")
    print(name, sha256(path.read_bytes()).hexdigest())
    return pd.read_csv(path, na_values=["UNK","unknown_age","N/A"," "], low_memory=False)

pad = read("metadata")
a, b = read("train_set"), read("val_set")
print("ISIC mirror split patient intersection",len(set(a.patient_id)&set(b.patient_id)))
isic = pd.concat([a,b],ignore_index=True)
for name, df, image, cols, pos, label in [
    ("PAD",pad,"img_id",["age","gender","region"],pad.diagnostic=="MEL","diagnostic"),
    ("ISIC",isic,"image_name",["age_approx","sex","anatom_site_general_challenge"],isic.target==1,"target")]:
    print(name, "rows",len(df),"unique images",df[image].nunique(),
          "missing patient ID",df.patient_id.isna().sum())
    print("missing fields",df[cols].isna().sum().to_dict())
    missing = df[cols].isna().any(axis=1)
    print("group images patients patients_with_positive")
    for key,mask in [("all",pos|~pos),("complete",~missing),("any_missing",missing),
                     ("all_missing",df[cols].isna().all(axis=1)),("positive",pos),("negative",~pos)]:
        print(key,int(mask.sum()),df.patient_id[mask].nunique(),df.patient_id[mask&pos].nunique())
    print(df.groupby(label).patient_id.agg(["size","nunique"]).to_string())
    print("both labels",int((pos.groupby(df.patient_id).nunique()>1).sum()))

def lower(n):
    p,z=.9,1.96
    return (p+z*z/(2*n)-z*(p*(1-p)/n+z*z/(4*n*n))**.5)/(1+z*z/n)
print("Wilson lower >=.88 for exactly 90%, multiples of ten",next(n for n in range(10,10000,10) if lower(n)>=.88))
