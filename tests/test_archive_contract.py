import importlib.util
from pathlib import Path
import pytest
spec=importlib.util.spec_from_file_location('archive_contract',Path(__file__).resolve().parents[1]/'scripts/audit_archive_contract.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
event_key,event_role,validate=m.event_key,m.event_role,m.validate

def thermal(valid):
    r=dict(asset_id='CUP5',source_id='TUM_UDS_CUP5_00007',asset_type='road_ev',component='thermal',task='coolant_inlet_temperature_monitoring',time_basis='source_timestamp_timezone_unspecified',as_of='2022-11-10T22:16:40',target='coolant_temp_inverter_inlet',horizon=0,horizon_unit='seconds',observed=None,estimate=None,unit='degC',interval=None,data_quality='insufficient_data',model=None,model_version='thermal-v1',review=False,notification=False,recommendation='Review source measurements.',evidence_domain='TUM research',fault_probability=None)
    if valid:r.update(observed=15.42,estimate=15.08,interval={'lower':14.36,'upper':15.8},data_quality='valid',model='persistence',forecast_issued_at='2022-11-10T22:16:30',expected_snapshot_at=r['as_of'])
    return r

def test_two_roles_without_changing_source_record():
    a,b=thermal(True),thermal(False);ac,bc=a.copy(),b.copy();_,ta=validate(a,'thermal');_,tb=validate(b,'thermal')
    assert ta==tb and event_key(a,ta)!=event_key(b,tb) and a==ac and b==bc
    assert event_role(a)=='monitoring_assessment' and event_role(b)=='input_quality'
    assert event_key(a,ta)==event_key(a.copy(),ta)

def test_ambiguous_role_rejected():
    r=thermal(False);r['forecast_issued_at']=r['as_of']
    with pytest.raises(ValueError):event_role(r)

def test_unavailable_warning_rejected():
    r=thermal(False);r['notification']=r['review']=True
    with pytest.raises(ValueError):validate(r,'thermal')

def test_future_issue_rejected():
    r=thermal(True);r['forecast_issued_at']='2022-11-10T22:16:50'
    with pytest.raises(ValueError):validate(r,'thermal')
