# RUN 495 Replay local app and JS verifier regression suites on synthetic packets.
import subprocess,sys
for name in ('differential','history'):
    subprocess.run([sys.executable,'v9/'+name+'.py'],check=True)
print('PASS web, service, storage and independent JS regression')
