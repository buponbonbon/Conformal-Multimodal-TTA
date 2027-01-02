# RUN 580 Existing local browser, REST, database replay and independent checker regression.
import subprocess as sp,sys
for name in ['differential','history']:sp.run([sys.executable,'v9/'+name+'.py'],check=True)
print('PASS existing audit browser, storage, API and independent JS checks')
