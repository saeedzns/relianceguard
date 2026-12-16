"""Structural inspection of Collab-CXR used for research/feasibility_report.md.

Prints schema, design counts, missingness and per-case prevalence of the reference label.
Deliberately computes NO human or AI performance metric.
"""
import pandas as pd

d=pd.read_csv('data/raw/collab_cxr/data_public.txt.gz',sep='\t',low_memory=False)
ai=d[d.alg_pred.notna()]
print(ai.groupby('pathology')['level'].agg(['min','max']).to_string())
e=d[(d.group_ground_truth==0)&(d.treatment!='warmup')]
print('non-GT, non-warmup rows',len(e),'readers',e.experiment_id.nunique())
reads=e.drop_duplicates(['uid_clean','patient_id','treatment'])
print('reads:',len(reads))
print(reads.groupby(['design','treatment']).size().unstack().to_string())
k=['uid_clean','patient_id','treatment','pathology']
print('duplicate read-pathology rows:',e.duplicated(k).sum())
air=reads[reads.with_ai==1]
print('AI reads',len(air),'unique reader-case',air[['experiment_id','patient_id']].drop_duplicates().shape[0])
print('AI reads per reader:',air.groupby('experiment_id').size().describe().round(1).to_dict())
print('readers per case (AI reads):',air.groupby('patient_id').experiment_id.nunique().describe().round(1).to_dict())
d3=reads[reads.design==3]
p=d3.groupby(['experiment_id','patient_id']).with_ai.agg(['min','max','count'])
print('design3 reader-case pairs',len(p),'with both NAI and AI:',((p['min']==0)&(p['max']==1)).sum())
d2=reads[reads.design==2]; p2=d2.groupby(['experiment_id','patient_id']).treatment.nunique(); print('design2 reader-case pairs',len(p2),'#envs',p2.value_counts().to_dict())
print('active_time missing',reads.active_time.isna().sum(),'quantiles',reads.active_time.quantile([.01,.5,.99]).round(1).to_dict())
tgt=sorted(p for p in ai.pathology.unique() if p not in('106_abnormal','78_support_device_hardware'))
print('targets',tgt)
cases=d.drop_duplicates(['patient_id','pathology'])
print(cases[cases.pathology.isin(tgt)].groupby('pathology').gt_binary_simple_us.agg(['sum','mean','count']).round(3).to_string())
t=e[e.pathology.isin(tgt)]
print('visible share by level', t.groupby('level').visible.mean().round(3).to_dict())
print('prob==0 share where not visible:', (t[t.visible==0].probability==0).mean())
print('experiment_session x design', reads.groupby('design').experiment_session.unique().to_dict())
