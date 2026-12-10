"""Check NC2023 nested role manifests against the disclosed EV registry."""
import argparse,csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'components/battery/ev_validation'
MANIFESTS=['reports/experiments/20261027_profile_v7_nested/roles.csv','reports/experiments/20261029_profile_v8_regularized/roles.csv','reports/experiments/20261104_conditional_v10/roles.csv','reports/experiments/20261105_feature_augmentation_v11/roles.csv']

def require(ok,msg):
    if not ok:raise ValueError(msg)

def read(root,name):
    with (root/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))

def ident(r):return (r['source'].removeprefix('NC2023_'),r['car'])

def verify(root=ROOT):
    exp=read(root,'data/splits/exposure_registry.csv');registry={ident(r):r for r in exp}
    require(len(exp)==len(registry)==347 and all(r['fresh_final_test_eligible']=='False' for r in exp),'exposure inventory')
    brands=('brand1','brand2','brand3');report=[]
    for name in MANIFESTS:
        rows=read(root,name)
        require(all(ident(r) in registry and ('label' not in r or r['label']==registry[ident(r)]['label']) for r in rows),'registry mismatch')
        require(all(r.get('response_fit')!='True' or (r['role']=='fit' and r['label']=='0') for r in rows),'response fit not normal-only')
        outer_count=inner_count=0; calibration_reuse={}
        for brand in brands:
            cohort={k for k in registry if k[0]==brand};seen=[]
            reuse=dict(outer_cal_fold_members=0,outer_cal_fold_members_reused=0,inner_role_instances=0,inner_validation_instances=0,inner_fit_instances=0)
            for fold in range(5):
                rs=[r for r in rows if r['source']==brand and int(r['fold'])==fold]
                out=[r for r in rs if r.get('inner','-1')=='-1']
                require(len(out)==len(cohort) and {ident(r) for r in out}==cohort,'outer partition')
                non_test={ident(r) for r in out if r['role']!='outer_development'}
                seen.extend(ident(r) for r in out if r['role']=='outer_development')
                cal={ident(r) for r in out if r['role']=='calibration'}; reused=set();reuse['outer_cal_fold_members']+=len(cal)
                for j in range(3):
                    ir=[r for r in rs if r.get('inner')==str(j)]
                    if not ir:continue
                    ids={ident(r) for r in ir}
                    require(len(ids)==len(ir) and ids<=non_test,'inner overlap or outer test exposure')
                    hits=[r for r in ir if ident(r) in cal];reused.update(ident(r) for r in hits)
                    reuse['inner_role_instances']+=len(hits);reuse['inner_validation_instances']+=sum(r['role']=='inner_validation' for r in hits);reuse['inner_fit_instances']+=sum(r['role']=='fit' for r in hits)
                    inner_count+=1
                reuse['outer_cal_fold_members_reused']+=len(reused)
                outer_count+=1
            require(len(seen)==len(cohort) and set(seen)==cohort,'outer cohort coverage')
            calibration_reuse[brand]=reuse
        report.append(dict(path=name,rows=len(rows),outer_partitions=outer_count,inner_partitions=inner_count,label_checked='label' in rows[0],normal_only_response_fit_checked='response_fit' in rows[0],calibration_reuse=calibration_reuse))
    ext=read(root,'data/splits/brand3_external_roles.csv')
    require(len(ext)==100 and len({r['car'] for r in ext})==100 and all(registry[('brand3',r['car'])]['label']==r['label'] for r in ext),'historical external inventory')
    return dict(status='passed',scope='manifest identity and exposure only; not raw preprocessing or cross-source physical identity',cohort=[dict(brand=b,vehicles=sum(k[0]==b for k in registry),positives=sum(int(v['label']) for k,v in registry.items() if k[0]==b)) for b in brands],fresh_eligible=0,historical_brand3=dict(calibration=sum(r['role']=='calibration' for r in ext),external_test=sum(r['role']=='external_test' for r in ext),all_exposed=100),audits=report)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=verify(a.root)
    with a.output.open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
    print(json.dumps(r,indent=2))
