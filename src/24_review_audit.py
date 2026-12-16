"""Audit the registered data and export aggregate supporting evidence only. No AI calls."""
from pathlib import Path
import hashlib, json, importlib, shutil
import pandas as pd
import numpy as np
from zoor.imports import ROOT, S, T, KEY, LOCAL, verify, git, lock
from zoor.analysis import coverage, score, secondary_keys, model_cells
from zoor.validate import draw
from zoor.coder import code, redact

D = ROOT/'data_local'
O = ROOT/'outputs'
P = ROOT.parents[1]/'manuscripts/13_zoonotic_outbreak_response/IJMR'
A = P/'support'
A.mkdir(parents=True, exist_ok=True)
def read(name):
    return pd.read_csv(D/name, keep_default_na=False)
def emit(frame,name):
    assert not {'id','note','token','cleared','start_raw','district'}.intersection(frame.columns)
    frame.to_csv(A/(name+'.csv'),index=False)

pins=verify()
assert pins.disk_sha256.tolist()==pd.read_csv(ROOT/'data/input_manifest.csv').disk_sha256.tolist()
for name,h in json.loads((ROOT/'data/approval_manifest.json').read_text())['git_blob_sha256'].items():
    lock(git(ROOT,'show','v0.1.0:'+name),h)
    assert (ROOT/name).read_bytes().replace(b'\r\n',b'\n')==git(ROOT,'show','v0.1.0:'+name).replace(b'\r\n',b'\n')
lock((D/'hold2_return_locked.xlsx').read_bytes(),'c4b2cf3300acdf642270652d89727d8be7c53b6f241d9427298051f5b2b188d1')
apps=read('appearances.csv')
notes=pd.concat([pd.read_parquet(S/'data_local'/n) for n in LOCAL if n.endswith('parquet')],ignore_index=True)
assert apps[KEY].equals(notes[KEY]) and len(apps)==15920 and apps.id.nunique()==15730
first=read('first_reports.csv').query("decision=='include'")
clear=read('cleared_first_reports.csv')
assert first.id.nunique()==len(first)==958
frame=clear.loc[clear.cleared.str.strip().ne(''),['id','cleared']].rename(columns={'cleared':'text'}).merge(read('reader_agreement.csv'),on='id')
keys=read('hold2_key_local.csv')
pd.testing.assert_frame_equal(draw(frame)[0],keys,check_dtype=False)
r=importlib.import_module('17_score_author_check')
raw=read('rule_first_reports.csv').set_index(['id','domain']).value
initial={(z['id'],k):v['value'] for z in map(json.loads,(D/'claude_first_reports.jsonl').read_text(encoding='utf8').splitlines()) for k,v in z['fields'].items()}
pre=read('precheck_adjudicated.csv').set_index(['id','domain']).value
invalid=set(frame.loc[frame.disagreement_fields.isin(['invalid_read','failed_read']),'id'])
initial={k:v for k,v in initial.items() if k[0] not in invalid}
author=read('hold2_author_locked.csv').set_index(['id','domain']).value
corrected=read('author_corrected_coding.csv').set_index(['id','domain']).value
assert len(pre)==8613 and pre.index.is_unique and len(author)==540
assert corrected.equals(author.reindex(pre.index).fillna(pre))
pairs=pd.DataFrame(dict(rule=raw.reindex(pre.index),ai=pd.Series(initial).reindex(pre.index),pre=pre,author=author.reindex(pre.index)))
assert (pairs.loc[pairs.rule==pairs.ai,'rule']==pairs.loc[pairs.rule==pairs.ai,'pre']).all()
report=[]
for name,group in pairs.reset_index().merge(keys[['id','agreement','weight']],how='left',on='id').groupby('domain'):
    def compare(g,ref,pred,label):
        a=g[ref].map(lambda x:r.binary(name,x))
        b=g[pred].map(lambda x:r.binary(name,x))
        w=g.weight if ref=='author' else np.ones(len(g))
        valid=g[ref].fillna('missing').ne('missing')&g[pred].fillna('missing').ne('missing')
        out=r.metrics(a,b,w)
        out.update(domain=name,reference=ref,reader=pred,stratum=label,total=len(g),
                   category_pairs=int(valid.sum()),exact_matches=int((valid & g[ref].eq(g[pred])).sum()),
                   binary_unpaired=len(g)-out['pairs'])
        for i in range(2):
            for j in range(2): out[f'n_{i}{j}']=int(((a==i)&(b==j)).sum())
        report.append(out)
    compare(group,'rule','ai','all readable')
    sample=group.dropna(subset=['author'])
    for pred in ['rule','ai','pre']:
        compare(sample,'author',pred,'weighted sample')
        for status,g in sample.groupby('agreement'):
            compare(g,'author',pred,'agreement' if status else 'disagreement or failure')
emit(pd.DataFrame(report),'reader_comparisons')
emit(read('hold2_reliability.csv'),'author_validation')
f=score(read('analysis_cells.csv'))
assert len(f)==4790 and set(f.id)==set(first.id)
assert f.set_index(['id','domain']).value.equals(corrected.reindex(f.set_index(['id','domain']).index).fillna('missing'))
mask=pd.read_csv(ROOT/'data/expected_actions.csv',keep_default_na=False)
for g in f.merge(mask,on='cell_id',suffixes=('','_ref'),validate='m:1').itertuples():
    assert g.start_ref<=g.period<=g.end_ref and g.domain==g.domain_ref and g.status==g.status_ref and g.canonical==g.canonical_ref
def rebuild(labels):
    c=f.copy()
    c['value']=labels.reindex(pd.MultiIndex.from_frame(c[['id','domain']])).fillna('missing').to_numpy()
    for k,t in [('control','animal_death'),('enquiry','bite_event')]:
        ix=c.domain.eq(k)&c.status.eq('conditional')
        c.loc[ix,'trigger']=c.loc[ix,'id'].map(labels.xs(t,level='domain')).fillna('missing')
    return score(c)
assert rebuild(corrected).eligible.equals(f.eligible)
e=f[f.eligible]
pair=f.pivot(index='id',columns='domain',values='y')[['notification','participation']].dropna()
emit(pair.value_counts().rename('reports').reset_index(),'exploratory_paired_actions')
within=e.groupby('id').agg(all_silent=('value',lambda v:v.eq('silent').all()),human=('human','first'),
                           words=('words','first'),fraction=('y','mean')).dropna(subset=['fraction'])
within['human']=pd.to_numeric(within.human,errors='coerce')
within['band']=pd.cut(within.words,[0,50,100,np.inf],labels=['1-50','51-100','101+'])
within['human_documented']=within.human.eq(1)
within['human_scored']=within.human.notna()
within['human_and_silent']=within.human_documented & within.all_silent
emit(within.groupby('band',observed=True).agg(reports=('fraction','size'),coverage=('fraction','mean'),
     human_scored=('human_scored','sum'),human_documented=('human_documented','sum'),
     human_and_silent=('human_and_silent','sum'),all_silent=('all_silent','sum')).reset_index(),'exploratory_detail')
cats=['done','planned','not_done','silent','unclear','missing']
cross=pd.crosstab([f.disease,f.domain],f.value.where(f.eligible,'excluded')).reindex(columns=cats+['excluded'],fill_value=0)
counts=f.assign(insufficient=f.status.eq('insufficient'),unknown=f.trigger.isin(['unknown','missing']),absent=f.trigger.eq('absent')).groupby(['disease','domain'])[['insufficient','unknown','absent','eligible']].sum()
detail=counts.join(cross)
assert detail[cats].sum(axis=1).equals(detail.eligible)
emit(detail.reset_index(),'disease_domain_categories')
emit(detail.groupby(level=1).sum().reset_index(),'action_categories')
reportdata=f.groupby(['id','disease','year']).agg(eligible=('eligible','sum'),scored=('y','count'),fraction=('y','mean'),documented=('y','sum'),words=('words','first'),appearances=('n_appearances','first')).reset_index()
reportdata['readable']=reportdata.words.gt(0)
reportdata['repeated']=reportdata.appearances.gt(1)
reportdata['applicable']=reportdata.eligible.gt(0)
for fields in [['disease','year'],['year'],['disease']]:
    g=reportdata.groupby(fields).agg(reports=('id','size'),appearances=('appearances','sum'),repeated=('repeated','sum'),readable=('readable','sum'),applicable=('applicable','sum'),scored=('fraction','count'),coverage=('fraction','mean'),documented=('documented','sum')).reset_index()
    emit(g,'flow_'+'_'.join(fields))
x=pd.read_csv(T/'outputs/full/p1_crosswalk.csv').query("in_scope=='yes'").copy()
x['listing']=np.select([x.on_idsp_p.eq('yes')|x.on_idsp_l.eq('yes')],['human'],default='neither')
x.loc[x.on_animal_schedule.eq('yes'),'listing']=x.listing.map({'human':'both','neither':'animal'})
assert x.listing.value_counts().to_dict()==dict(both=9,human=17,animal=31,neither=33)
f['listing']=secondary_keys(f.disease).map(x.set_index('disease_id').listing)
assert f.listing.notna().all()
rows=[]
def summarise(name,c,kind):
    s=coverage(c)
    rows.append(dict(analysis=name,kind=kind,diseases=c.disease.nunique(),reports=c.id.nunique(),estimable_diseases=c.loc[c.y.notna(),'disease'].nunique(),**{k:v for k,v in s.items() if k!='denominators'}))
for n,c in [('before author',rebuild(pre)),('primary',f),('eligible model cells',f[f.domain.isin(['enquiry','participation','notification'])&f.status.eq('routine')]),('follow-up starts',f[f.follow_up_start])]:
    summarise(n,c,'registered or model support')
for n,c in [('exclude joint follow-up',f[f.domain.ne('joint follow-up')]),('exclude OH23 notification',f[~(f.domain.eq('notification')&f.source_y.eq('OH23'))]),('exclude general ID20 participation',f[~(f.domain.eq('participation')&f.source_y.eq('ID20'))]),('exclude all three interpretive decisions',f[~(f.domain.eq('joint follow-up')|(f.domain.eq('notification')&f.source_y.eq('OH23'))|(f.domain.eq('participation')&f.source_y.eq('ID20')))]),('exclude enquiry',f[f.domain.ne('enquiry')]),('2021 onwards',f[f.year>=2021])]:
    summarise(n,c,'post hoc')
for n in ['both','one side','neither','human','animal']:
    summarise(n,f[f.listing.isin(['human','animal'] if n=='one side' else [n])],'secondary listing')
emit(pd.DataFrame(rows),'coverage_checks')
print(pd.DataFrame(rows)[['analysis','reports','n','mean','equal_disease','low','high']].to_string(index=False))
print(detail.groupby(level=1).sum().to_string())
# Re-evaluate later notes locally. Never assign a later disease from its first report.
dictionary=pd.read_csv(ROOT/'data/disease_dictionary.csv',keep_default_na=False).set_index('name').canonical
later={}
for z in map(json.loads,(D/'claude_later_appearances.jsonl').read_text(encoding='utf8').splitlines()):
    if z['appearance_id'] not in later or z['success']: later[z['appearance_id']]=z
assert len(later)==first.n_appearances.sum()-len(first)
after=[]
for z in later.values():
    a=apps[(apps.id==z['id'])&(apps.report_year==z['year'])&(apps.report_week==z['week'])&(apps.section==z['section'])]
    assert len(a)==1
    a=a.iloc[0]
    disease=dictionary[a.disease]
    if disease!=first.set_index('id').at[a.id,'canonical']: continue
    rules=code(redact(notes.iloc[int(a.source_row)-1].note))
    for k in f.domain.unique():
        v=rules[k]['value']
        match=z['success'] and v==z['fields'][k]['value']
        ok=f.loc[(f.id==a.id)&(f.domain==k),'eligible'].item()
        after.append(dict(id=a.id,disease=disease,domain=k,value=v if match else 'missing',eligible=ok,matched=match,valid=z['success']))
after=pd.DataFrame(after)
emit(after.groupby(['valid','matched','eligible']).size().rename('fields').reset_index(),'later_read_audit')
s=coverage(f,appearances=after)
print('Later agreement only',s)
emit(pd.DataFrame([{k:v for k,v in s.items() if k!='denominators'}]),'later_agreement_only')
print('Reader differences',int((pre!=read('original_report_wide/precheck_adjudicated.csv').set_index(['id','domain']).value).sum()) if (D/'original_report_wide').exists() else 'archive unavailable')
print('single action reports',reportdata.query('eligible==scored and documented==scored and scored>0').scored.value_counts().to_dict())
print('all silent',int(e.groupby('id').value.apply(lambda x:x.eq('silent').all()).sum()))
print('timing',f[f.follow_up_start].id.nunique())
print('unscorable',reportdata.query('eligible>0 and scored==0').disease.value_counts())
print('counts',reportdata.groupby('disease').fraction.agg(['count','mean']))
print('model support',f[f.status.eq('routine')&f.domain.isin(['enquiry','participation','notification'])&f.y.notna()].groupby('disease').y.agg(['size','sum']))
