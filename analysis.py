"""Reproducible banking retention analysis. Run: python analysis.py"""
from pathlib import Path
import pandas as pd
import numpy as np
BASE=Path(__file__).resolve().parent
REQUIRED=['CustomerId','CreditScore','Geography','Gender','Age','Tenure','Balance','NumOfProducts','HasCrCard','IsActiveMember','EstimatedSalary','Exited']
def load(source):
    d=pd.read_csv(source)
    missing=set(REQUIRED)-set(d.columns)
    if missing: raise ValueError(f'Missing columns: {missing}')
    if d[REQUIRED].isna().any().any() or d.CustomerId.duplicated().any(): raise ValueError('Missing values or duplicate customer IDs; investigate before analysis.')
    for c in ['HasCrCard','IsActiveMember','Exited']:
        if not d[c].isin([0,1]).all(): raise ValueError(f'Invalid binary field: {c}')
    if not d.NumOfProducts.isin([1,2,3,4]).all() or (d[['Balance','EstimatedSalary','Tenure']]<0).any().any(): raise ValueError('Invalid product count or negative amount/tenure.')
    return d.drop(columns=['Surname'],errors='ignore')
def enrich(d,balance_cut,salary_cut):
    d=d.copy(); a=d.IsActiveMember.eq(1); p=d.NumOfProducts; h=d.Balance.ge(balance_cut)
    d['HighBalance']=h.astype(int)
    d['EngagementProfile']=np.select([a & p.eq(1),a,~a & h],['Active low-product','Active engaged','Inactive high-balance'],default='Inactive disengaged')
    d['ProductGroup']=np.where(p.eq(1),'Single product','Multiple products')
    d['BalanceTier']=np.where(h,'High balance','Other balance')
    d['SalaryBalanceMismatch']=np.where(d.EstimatedSalary.ge(salary_cut)&d.Balance.lt(balance_cut),'High salary / lower balance','Other')
    # Transparent heuristic, not a fitted probability; product depth is not necessarily protective.
    d['RelationshipScore']=50*d.IsActiveMember+50*(p-1)/3
    d['RelationshipTier']=pd.cut(d.RelationshipScore,[-1,33.333334,66.666667,100],labels=['Low','Medium','High'])
    d['StickyProfile']= (a & p.eq(2)).astype(int)
    d['PremiumInactive']=(~a & h).astype(int)
    return d
def summary(d,cols):
    t=d.groupby(cols,observed=True,dropna=False).Exited.agg(Customers='size',Churned='sum',ChurnRate='mean').reset_index()
    t['Retained']=t.Customers-t.Churned; t['RetentionRate']=1-t.ChurnRate
    return t
def metrics(d):
    a=d[d.IsActiveMember.eq(1)]; i=d[d.IsActiveMember.eq(0)]; h=d[d.HighBalance.eq(1)]; card=d[d.HasCrCard.eq(1)]; no=d[d.HasCrCard.eq(0)]
    ar=a.Exited.mean(); ir=i.Exited.mean()
    return {'Customers':len(d),'Churned':int(d.Exited.sum()),'Churn rate':d.Exited.mean(),'Retention rate':1-d.Exited.mean(),'Engagement retention ratio':(1-ar)/(1-ir) if pd.notna(ir) and ir!=1 else np.nan,'Product depth index':d.NumOfProducts.mean(),'High-balance disengagement rate':1-h.IsActiveMember.mean(),'Credit card stickiness score':1-card.Exited.mean(),'Card retention uplift (pp)':100*(no.Exited.mean()-card.Exited.mean()),'Relationship strength index':d.RelationshipScore.mean(),'Premium inactive customers':int(d.PremiumInactive.sum())}
def tables(d):
    return {k:summary(d,c) for k,c in {'engagement':['IsActiveMember'],'products':['NumOfProducts'],'single_multi':['ProductGroup'],'profiles':['EngagementProfile'],'balance_activity':['BalanceTier','IsActiveMember'],'salary_mismatch':['SalaryBalanceMismatch'],'card':['HasCrCard'],'product_activity':['NumOfProducts','IsActiveMember'],'relationship':['RelationshipTier'],'sticky':['StickyProfile'],'geography':['Geography']}.items()}
if __name__=='__main__':
    d=load(BASE/'European_Bank.csv'); b=d.Balance.quantile(.75); s=d.EstimatedSalary.median(); d=enrich(d,b,s)
    out=BASE/'outputs';out.mkdir(exist_ok=True)
    d.to_csv(out/'Cleaned_Customers.csv',index=False)
    for k,t in tables(d).items(): t.to_csv(out/f'{k}.csv',index=False)
    pd.DataFrame(metrics(d).items(),columns=['KPI','Value']).to_csv(out/'KPIs.csv',index=False)
    pd.DataFrame([{'Balance_threshold':b,'Salary_threshold':s}]).to_csv(out/'Thresholds.csv',index=False)
    print(pd.Series(metrics(d)));print('Thresholds:',b,s)
