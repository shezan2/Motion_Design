# python3 scripts/vp.py NAME JOB_URL : save the Virality Predictor numbers for a cut, print them next to earlier cuts
import re,sys,json,subprocess,glob
if len(sys.argv)>2:
    s=subprocess.run(['curl','-sS',sys.argv[2]],capture_output=True,text=True,check=True).stdout
    for m in re.findall(r'<script[^>]*>(.*?)</script>',s,flags=re.S):
        if '"global_scores_by_frame"' in m and len(m)<1e5:
            d=json.loads(m);json.dump({'scores':d['scores'],'norm':[d['normalization']['lo_percentile_1'],d['normalization']['hi_percentile_99']],'global':d['global_scores_by_frame'],'regions':{r['id']:r['values_by_frame'] for r in d['regions']}},open(f'loop/predictor_{sys.argv[1]}.json','w'),indent=1)
for f in sorted(glob.glob('loop/predictor_*.json')):
    d=json.load(open(f));n=f[15:-5];c=d['scores'];print(f"\n{n:10} overall {c['overall_score']} hook {c['hook_score']} brain {c['brain_engagement']} viral {c['viral_potential']} sustain {c['sustain']} peak@{c['peak_second']}s")
    if 'norm' in d:
        lo,hi=d['norm'];raw=lambda v:[lo+x*(hi-lo) for x in v];g=raw(d['global']);m=lambda v:1000*sum(v)/len(v)
        print(f"{'':10} RAW response x1000: mean {m(g):.0f}  first 3s {m(g[:4]):.0f}  | visual {m(raw(d['regions']['visual_occipital'])):.0f} auditory {m(raw(d['regions']['auditory_temporal'])):.0f} language {m(raw(d['regions']['language_frontotemporal'])):.0f} attention {m(raw(d['regions']['frontoparietal_attention'])):.0f}")
    if len(sys.argv)>1 and n in sys.argv[1:] or n=='base':
        for k,v in [('global',d['global']),*d['regions'].items()]:print(f'  {k[:16]:16}',' '.join(f'{int(x*100):2d}' for x in v))
