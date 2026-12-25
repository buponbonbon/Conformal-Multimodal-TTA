import csv
from pathlib import Path
p=Path('results/E116')
rows=list(csv.reader((p/'hits.tsv').open(),delimiter='\t'))
groups={'label audit or estimation':[1,8],'ROC comparison':[61],'robustness or evaluation':[33,44,84,85,86,93,121],'noise handling and related training':[ *range(2,8),9,*range(20,33),34,35,36],'uncertainty':[141,143,144,148,149,150,151,156,159,160]}
seen=set()
with (p/'screen.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 w.writerow(['row','topic','query','doi','year','journal','title'])
 for label,ids in groups.items():
  for i in ids:
   row=rows[i-1]
   assert row[1] not in seen and row[3]=='Neurocomputing'
   seen.add(row[1]);w.writerow([i,label,*row])
print(len(seen))
