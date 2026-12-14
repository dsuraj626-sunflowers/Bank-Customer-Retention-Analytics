from analysis import BASE, load
import sqlite3
import pandas as pd
(BASE/'outputs').mkdir(exist_ok=True)
con=sqlite3.connect(':memory:')
load(BASE/'European_Bank.csv').to_sql('bank',con,index=False)
# Statements in supplied SQL contain no literal semicolons.
for i,s in enumerate((BASE/'analysis.sql').read_text().split(';'),1):
    if not s.strip(): continue
    cur=con.execute(s)
    if cur.description:
        df=pd.DataFrame(cur.fetchall(),columns=[c[0] for c in cur.description]);df.to_csv(BASE/'outputs'/f'SQL_{i:02}.csv',index=False)
        print(f'Query {i}: {len(df)} rows');print(df.head(10).to_string(index=False))
