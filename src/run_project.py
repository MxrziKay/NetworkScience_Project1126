"""One-command reproducibility, launches each large NetworkX stage as a fresh process."""
import argparse,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--zip',default='data/twitch.zip');p.add_argument('--output',default='.')
p.add_argument('--trials',type=int,default=24);p.add_argument('--model-reps',type=int,default=3);p.add_argument('--null-reps',type=int,default=3)
a=p.parse_args();base=Path(__file__).parent
for lang in ['ENGB','DE']:
    common=['--zip',a.zip,'--lang',lang,'--output',a.output]
    for script,extra in [('run_core.py',[]),
                         ('run_attacks.py',['--trials',str(a.trials)]),
                         ('run_models.py',['--reps',str(a.model_reps)]),
                         ('run_null.py',['--reps',str(a.null_reps)])]:
        print('RUNNING',lang,script,flush=True)
        subprocess.run([sys.executable,str(base/script),*common,*extra],check=True)
subprocess.run([sys.executable,str(base/'aggregate.py'),'--zip',a.zip,'--output',a.output,'--trials',str(a.trials),'--model-reps',str(a.model_reps),'--null-reps',str(a.null_reps)],check=True)
print('Twitch project analysis complete')
