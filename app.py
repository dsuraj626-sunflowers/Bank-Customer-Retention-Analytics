import streamlit as st
import pandas as pd
from analysis import BASE, load, enrich, metrics, tables
st.set_page_config(page_title='Bank Retention Analytics',page_icon='🏦',layout='wide')
st.title('Customer engagement & product utilization')
st.caption('European Bank | 2025 cohort | Descriptive retention analytics')
@st.cache_data
def get_data(): return load(BASE/'European_Bank.csv')
raw=get_data()
with st.sidebar:
    st.header('Analysis filters')
    geo=st.multiselect('Geography',sorted(raw.Geography.unique()),default=sorted(raw.Geography.unique()))
    activity=st.selectbox('Engagement',['All','Active','Inactive'])
    products=st.slider('Number of products',1,4,(1,4))
    balance=st.number_input('High-balance threshold',min_value=0.,value=float(raw.Balance.quantile(.75)),step=1000.,format='%.2f')
    salary=st.number_input('High-salary threshold',min_value=0.,value=float(raw.EstimatedSalary.median()),step=1000.,format='%.3f')
    salary_min=st.number_input('Minimum salary filter',min_value=0.,value=0.,step=1000.)
    balance_min=st.number_input('Minimum balance filter',min_value=0.,value=0.,step=1000.)
d=enrich(raw,balance,salary)
d=d[d.Geography.isin(geo)&d.NumOfProducts.between(*products)&d.Balance.ge(balance_min)&d.EstimatedSalary.ge(salary_min)]
if activity!='All': d=d[d.IsActiveMember.eq(int(activity=='Active'))]
if d.empty: st.warning('No customers match your filters.'); st.stop()
m=metrics(d); t=tables(d)
cols=st.columns(4)
for c,k in zip(cols,['Customers','Churned','Churn rate','Retention rate']): c.metric(k,f'{m[k]:.2%}' if 'rate' in k else f'{m[k]:,}')
cols=st.columns(5)
for c,k,fmt in zip(cols,['Engagement retention ratio','Product depth index','High-balance disengagement rate','Credit card stickiness score','Relationship strength index'],['.2f','.2f','.2%','.2%','.1f']):
    c.metric(k,format(m[k],fmt) if pd.notna(m[k]) else 'N/A')
st.caption('Definitions: active retention / inactive retention; mean products; inactive / high-balance customers; cardholder retention; mean heuristic score (0–100). N/A means denominator or subgroup unavailable.')
def show(key,label,rename=None):
    df=t[key].copy()
    if rename: df.iloc[:,0]=df.iloc[:,0].map(rename)
    st.subheader(label)
    chart=df.copy(); chart['Churn (%)']=100*chart.ChurnRate
    st.bar_chart(chart,x=chart.columns[0],y='Churn (%)')
    st.dataframe(df.style.format({'ChurnRate':'{:.2%}','RetentionRate':'{:.2%}'}),hide_index=True,use_container_width=True)
a,b,c,e=st.tabs(['Engagement','Product utilization','Premium risk','Relationship strength'])
with a:
    show('engagement','Churn by activity',{0:'Inactive',1:'Active'}); show('profiles','Engagement profiles'); show('geography','Geographic context')
with b:
    show('products','Churn by product count'); show('single_multi','Single vs multiple products'); show('card','Credit card ownership',{0:'No card',1:'Cardholder'}); st.dataframe(t['product_activity'].style.format({'ChurnRate':'{:.2%}','RetentionRate':'{:.2%}'}),hide_index=True)
with c:
    st.metric('High-balance inactive customers',m['Premium inactive customers'])
    st.dataframe(t['balance_activity'].style.format({'ChurnRate':'{:.2%}','RetentionRate':'{:.2%}'}),hide_index=True)
    show('salary_mismatch','Salary / balance mismatch')
    risk=d[d.PremiumInactive.eq(1)&d.Exited.eq(0)][['CustomerId','Geography','Balance','EstimatedSalary','NumOfProducts','RelationshipScore']].sort_values('Balance',ascending=False)
    st.write('Retained premium inactive customers for review (not predicted churn)'); st.dataframe(risk,hide_index=True)
    st.download_button('Export review list',risk.to_csv(index=False),'premium_review.csv','text/csv')
with e:
    show('relationship','Relationship score tiers');show('sticky','Active two-product profile',{0:'Other',1:'Active + 2 products'})
    st.info('Score = 50 × active + 50 × (products − 1)/3. It is a depth/activity indicator, not a calibrated risk model. High scores can still have high churn; compare observed rates and counts.')
st.caption('Single-year observational data. No causal or temporal conclusions. Product identities, currency and transactions are unspecified. Use only authorized customer data.')
