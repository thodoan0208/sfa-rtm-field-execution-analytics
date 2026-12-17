"""Reproducible synthetic SFA case; no connection to any vendor system."""
from pathlib import Path
import csv, random, sqlite3, json
from datetime import date,timedelta
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
rng=random.Random(42)
def write(name,rows):
    pd.DataFrame(rows).to_csv(ROOT/'data'/f'{name}.csv',index=False)
def main():
    for folder in ['data','results']: (ROOT/folder).mkdir(exist_ok=True)
    outlets=[]
    for i in range(120):
        route=i//10
        outlets.append(dict(outlet_id=f'O{i+1:03}',region=['North','Central','South'][route//4],distributor=f'D{route//2+1:02}',route=f'R{route+1:02}',sr=f'SR{route+1:02}',active=1))
    visits=[]; sfa=[]; lines=[]; days=28
    for d in range(days):
        dt=(date(2026,11,1)+timedelta(days=d)).isoformat()
        for i,o in enumerate(outlets):
            if (i+d)%2: continue
            route=o['route']; weak=route=='R12'
            done=int(rng.random() < (.69 if weak else .91))
            ordered=int(done and rng.random()<(.49 if weak else .73))
            vid=f'V{len(visits)+1:05}'
            visits.append(dict(visit_id=vid,date=dt,outlet_id=o['outlet_id'],route=route,sr=o['sr'],planned=1,completed=done,order_captured=ordered))
            if ordered:
                oid=f'S{len(sfa)+1:05}'; amount=0
                for sku in rng.sample(['SKU_A','SKU_B','SKU_C','SKU_D'],rng.randint(1,3)):
                    qty=rng.randint(1,10); price={'SKU_A':10000,'SKU_B':15000,'SKU_C':20000,'SKU_D':25000}[sku]
                    amount+=qty*price; lines.append(dict(order_id=oid,sku=sku,qty=qty,unit_price_vnd=price,line_value_vnd=qty*price))
                sfa.append(dict(order_id=oid,visit_id=vid,date=dt,outlet_id=o['outlet_id'],amount_vnd=amount))
    dms=[dict(order_id=o['order_id'],amount_vnd=o['amount_vnd']+(5000 if i%71==0 else 0)) for i,o in enumerate(sfa) if i%83!=0]
    sap=[dict(order_id=o['order_id'],amount_vnd=o['amount_vnd']+(10000 if i%97==0 else 0)) for i,o in enumerate(dms) if i%89!=0]
    sap.append(dict(order_id='ORPHAN01',amount_vnd=30000))
    master_upload=[dict(o) for o in outlets]+[dict(outlets[0]),dict(outlet_id='O999',region='South',distributor='D06',route='R99',sr='SR99',active=1)]
    for name,rows in [('outlets',outlets),('visits',visits),('sfa_orders',sfa),('order_lines',lines),('dms_orders',dms),('sap_orders',sap),('master_upload_staging',master_upload)]:
        write(name,rows)
    tickets=[dict(ticket_id='T001',category='Access',priority='High',status='Open',owner='SFA support',issue='SR cannot log in'),dict(ticket_id='T002',category='Master data',priority='High',status='In progress',owner='RTM',issue='Duplicate outlet in upload'),dict(ticket_id='T003',category='Integration',priority='High',status='Open',owner='Vendor',issue='Missing order in DMS')]
    write('tickets',tickets)
    pd.DataFrame([{'sku':'SKU_A','price_vnd':10000,'effective_from':'2026-11-01','effective_to':'2026-11-30'},{'sku':'SKU_B','price_vnd':15000,'effective_from':'2026-11-01','effective_to':'2026-11-30'}]).to_csv(ROOT/'data/price_upload_template.csv',index=False)
    pd.DataFrame([{'promotion_id':'P01','sku':'SKU_A','discount_pct':10,'start_date':'2026-11-10','end_date':'2026-11-17'}]).to_csv(ROOT/'data/promotion_upload_template.csv',index=False)
    pd.DataFrame([{'route':f'R{i+1:02}','month':'2026-11','target_orders':100} for i in range(12)]).to_csv(ROOT/'data/target_upload_template.csv',index=False)
    db=sqlite3.connect(ROOT/'results/sfa.sqlite')
    for path in (ROOT/'data').glob('*.csv'):
        pd.read_csv(path).to_sql(path.stem,db,index=False,if_exists='replace')
    db.executescript((ROOT/'sql/analytics.sql').read_text())
    route=pd.read_sql_query('select * from route_kpis order by route',db)
    rec=pd.read_sql_query('select * from reconciliation where status != "MATCH"',db)
    quality=pd.read_sql_query('select * from master_exceptions',db)
    nd=pd.read_sql_query('select * from numeric_distribution',db)
    total=pd.read_sql_query('select * from overall_kpis',db)
    for name,frame in [('route_kpis',route),('reconciliation_exceptions',rec),('master_exceptions',quality),('numeric_distribution',nd),('overall_kpis',total)]: frame.to_csv(ROOT/'results'/f'{name}.csv',index=False)
    checks=[]
    def check(test,condition):
        checks.append(dict(test=test,result='PASS' if condition else 'FAIL')); assert condition,test
    check('Unique approved outlet IDs',len(outlets)==len({o['outlet_id'] for o in outlets}))
    check('No order captured without completed visit',all(not v['order_captured'] or v['completed'] for v in visits))
    check('Order lines sum to header',sum(l['line_value_vnd'] for l in lines)==sum(o['amount_vnd'] for o in sfa))
    check('Staging flags duplicate and invalid route',set(quality.issue)=={'DUPLICATE_OUTLET','INVALID_ROUTE_OR_ASSIGNMENT'})
    check('Reconciliation detects missing and mismatched orders',{'MISSING_DMS','MISSING_SAP','AMOUNT_MISMATCH','MISSING_SFA'}.issubset(set(rec.status)))
    check('Visit compliance is bounded',route.visit_compliance_pct.between(0,100).all())
    pd.DataFrame(checks).to_csv(ROOT/'results/uat_test_results.csv',index=False)
    fig,ax=plt.subplots(figsize=(10,4.7))
    x=range(len(route)); ax.bar([i-.19 for i in x],route.visit_compliance_pct,.38,label='Visit compliance',color='#184e77'); ax.bar([i+.19 for i in x],route.strike_rate_pct,.38,label='Strike rate',color='#48a999')
    ax.set_xticks(list(x),route.route); ax.set_ylim(0,100); ax.set_ylabel('%'); ax.set_title('Field execution by route | Synthetic data, November 2026'); ax.legend(loc='lower left'); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig(ROOT/'results/route_performance.png',dpi=170); plt.close(fig)
    db.close(); print(total.to_string(index=False)); print(rec.status.value_counts().to_string()); print('All UAT checks passed:',len(checks))
if __name__=='__main__': main()
