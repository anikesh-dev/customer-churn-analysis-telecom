import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings('ignore')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, ttest_ind
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve

import os
HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, 'Telco_customer_churn.xlsx'),
              os.path.join(HERE, '..', 'data', 'Telco_customer_churn.xlsx')]
RAW = next((f for f in CANDIDATES if os.path.exists(f)), None)
if RAW:
    df = pd.read_excel(RAW)
else:
    print('Original Kaggle xlsx not found, using data/telco_clean.csv instead')
    df = pd.read_csv(os.path.join(HERE, '..', 'data', 'telco_clean.csv'))
os.makedirs(os.path.join(HERE, '..', 'output'), exist_ok=True)
os.chdir(os.path.join(HERE, '..', 'output'))   # charts and results are saved in the output folder
R = {}
R['rows'], R['cols'] = df.shape
df['Total Charges'] = pd.to_numeric(df['Total Charges'].astype(str).str.strip().replace('', np.nan))
R['blank_tc'] = int(df['Total Charges'].isna().sum())
R['blank_tc_tenure'] = df.loc[df['Total Charges'].isna(),'Tenure Months'].unique().tolist()
df['Total Charges'] = df['Total Charges'].fillna(0)
R['dups'] = int(df.duplicated('CustomerID').sum())
R['churned'] = int(df['Churn Value'].sum()); R['retained'] = R['rows']-R['churned']
R['churn_rate'] = round(df['Churn Value'].mean()*100,2)
R['mc_total'] = round(df['Monthly Charges'].sum(),2)
R['mc_churn'] = round(df.loc[df['Churn Value']==1,'Monthly Charges'].sum(),2)
R['mc_share'] = round(R['mc_churn']/R['mc_total']*100,2)
R['tc_churn'] = round(df.loc[df['Churn Value']==1,'Total Charges'].sum(),2)
R['avg_mc_churn']=round(df.loc[df['Churn Value']==1,'Monthly Charges'].mean(),2)
R['avg_mc_stay']=round(df.loc[df['Churn Value']==0,'Monthly Charges'].mean(),2)
R['avg_ten_churn']=round(df.loc[df['Churn Value']==1,'Tenure Months'].mean(),2)
R['avg_ten_stay']=round(df.loc[df['Churn Value']==0,'Tenure Months'].mean(),2)
R['med_ten_churn']=float(df.loc[df['Churn Value']==1,'Tenure Months'].median())
R['med_ten_stay']=float(df.loc[df['Churn Value']==0,'Tenure Months'].median())
R['avg_cltv_churn']=round(df.loc[df['Churn Value']==1,'CLTV'].mean(),0)
R['avg_cltv_stay']=round(df.loc[df['Churn Value']==0,'CLTV'].mean(),0)
R['t_mc']=[round(float(x),4) for x in ttest_ind(df.loc[df['Churn Value']==1,'Monthly Charges'],df.loc[df['Churn Value']==0,'Monthly Charges'],equal_var=False)]
R['t_ten']=[float(x) for x in ttest_ind(df.loc[df['Churn Value']==1,'Tenure Months'],df.loc[df['Churn Value']==0,'Tenure Months'],equal_var=False)]
R['states']=df['State'].unique().tolist(); R['cities']=int(df['City'].nunique())
R['desc']=df[['Tenure Months','Monthly Charges','Total Charges','CLTV','Churn Score']].describe().round(2).to_dict()

df['Tenure Group']=pd.cut(df['Tenure Months'],[-1,12,24,48,60,72],labels=['0-12','13-24','25-48','49-60','61-72'])
df['Charge Group']=pd.cut(df['Monthly Charges'],[0,35,70,105,200],labels=['Below 35','35-70','70-105','Above 105'])
cats=['Gender','Senior Citizen','Partner','Dependents','Phone Service','Multiple Lines','Internet Service','Online Security','Online Backup','Device Protection','Tech Support','Streaming TV','Streaming Movies','Contract','Paperless Billing','Payment Method','Tenure Group','Charge Group']
tabs={}; chi={}
for c in cats:
    g=df.groupby(c,observed=True)['Churn Value'].agg(['count','sum','mean']); g['mean']=(g['mean']*100).round(2)
    g.columns=['Customers','Churned','Churn %']
    tabs[c]=g.reset_index().astype({c:str}).to_dict('records')
    ct=pd.crosstab(df[c],df['Churn Value']); x2,p,dof,_=chi2_contingency(ct)
    chi[c]=[round(x2,2),int(dof),float(p)]
R['tabs']=tabs; R['chi']=chi
cr=df.loc[df['Churn Value']==1,'Churn Reason'].value_counts()
R['reasons']=[[k,int(v),round(v/R['churned']*100,2)] for k,v in cr.head(10).items()]
def cat_reason(s):
    s=s.lower()
    if any(k in s for k in ['competitor','price','charges','data','speed']): return 'Competitor / Price / Service plan'
    if any(k in s for k in ['attitude','support','service','dissatisfied','product','network','reliability','limited']): return 'Service / Support / Attitude'
    return 'Personal / Other'
# reasons category (competitor, attitude, dissatisfaction, price, other)
def rc(s):
    if s.startswith('Competitor'): return 'Competitor'
    if s.startswith('Attitude'): return 'Attitude of staff'
    if s.startswith('Price'): return 'Price'
    if s in ['Network reliability','Product dissatisfaction','Service dissatisfaction','Poor expertise of online support','Poor expertise of phone support','Limited range of services','Lack of self-service on Website','Long distance charges','Extra data charges','Lack of affordable download/upload speed']: return 'Service / Product quality'
    return 'Other (moved, deceased, unknown)'
df['RC']=df['Churn Reason'].fillna('').map(lambda s: rc(s) if s else '')
R['reason_cat']=[[k,int(v),round(v/R['churned']*100,2)] for k,v in df.loc[df['Churn Value']==1,'RC'].value_counts().items()]
R['all_reasons']=[[k,int(v)] for k,v in cr.items()]

# combo segment
seg=df[(df['Contract']=='Month-to-month')&(df['Internet Service']=='Fiber optic')&(df['Tenure Months']<=12)]
R['seg']=[len(seg),round(seg['Churn Value'].mean()*100,2),int(seg['Churn Value'].sum())]
seg2=df[(df['Contract']=='Two year')]
R['two_year']=[len(seg2),round(seg2['Churn Value'].mean()*100,2)]
top=df[(df['Contract']=='Month-to-month')&(df['Payment Method']=='Electronic check')]
R['m2m_echeck']=[len(top),round(top['Churn Value'].mean()*100,2)]
nosupport=df[(df['Internet Service']!='No')&(df['Tech Support']=='No')&(df['Online Security']=='No')]
R['nosup']=[len(nosupport),round(nosupport['Churn Value'].mean()*100,2)]
cc=df.groupby('City')['Churn Value'].agg(['count','mean']); cc=cc[cc['count']>=50].sort_values('mean',ascending=False).head(5)
R['city']=[[i,int(r['count']),round(r['mean']*100,2)] for i,r in cc.iterrows()]
R['corr']=df[['Tenure Months','Monthly Charges','Total Charges','CLTV','Churn Value']].corr().round(3).to_dict()

# charts
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
C1,C2='#1f4e79','#c0504d'
def save(n): plt.tight_layout(); plt.savefig(f'c_{n}.png',dpi=150); plt.close()
fig,ax=plt.subplots(figsize=(5,4)); ax.pie([R['retained'],R['churned']],labels=['Retained','Churned'],autopct='%1.1f%%',colors=[C1,C2],startangle=90,wedgeprops={'edgecolor':'white'}); save('churn_dist')
def bar(col,n,title,rot=0,order=None):
    t=pd.DataFrame(tabs[col]); 
    fig,ax=plt.subplots(figsize=(6.2,3.8)); b=ax.bar(t[col],t['Churn %'],color=C1)
    for r,v in zip(b,t['Churn %']): ax.text(r.get_x()+r.get_width()/2,v+0.7,f'{v:.1f}%',ha='center',fontsize=9)
    ax.axhline(R['churn_rate'],color=C2,ls='--',lw=1); ax.text(len(t)-0.5,R['churn_rate']+0.8,f"Overall {R['churn_rate']}%",color=C2,ha='right',fontsize=8)
    ax.set_ylabel('Churn rate (%)'); ax.set_title(title,fontsize=11); plt.xticks(rotation=rot,ha='right' if rot else 'center'); save(n)
bar('Contract','contract','Churn rate by contract type')
bar('Internet Service','internet','Churn rate by internet service')
bar('Payment Method','payment','Churn rate by payment method',rot=15)
bar('Tenure Group','tenure','Churn rate by tenure group (months)')
bar('Charge Group','charge','Churn rate by monthly charge group ($)')
bar('Tech Support','techsup','Churn rate by tech support')
bar('Online Security','onsec','Churn rate by online security')
bar('Senior Citizen','senior','Churn rate by senior citizen status')
bar('Gender','gender','Churn rate by gender')
bar('Dependents','dep','Churn rate by dependents')
fig,ax=plt.subplots(figsize=(6.2,3.8)); ax.hist([df.loc[df['Churn Value']==0,'Tenure Months'],df.loc[df['Churn Value']==1,'Tenure Months']],bins=12,label=['Retained','Churned'],color=[C1,C2]); ax.legend(); ax.set_xlabel('Tenure (months)'); ax.set_ylabel('Customers'); ax.set_title('Tenure distribution by churn status',fontsize=11); save('tenure_hist')
fig,ax=plt.subplots(figsize=(6.2,3.8)); ax.hist([df.loc[df['Churn Value']==0,'Monthly Charges'],df.loc[df['Churn Value']==1,'Monthly Charges']],bins=12,label=['Retained','Churned'],color=[C1,C2]); ax.legend(); ax.set_xlabel('Monthly charges ($)'); ax.set_ylabel('Customers'); ax.set_title('Monthly charges distribution by churn status',fontsize=11); save('mc_hist')
fig,ax=plt.subplots(figsize=(6.2,3.8)); rs=pd.DataFrame(R['reasons'][::-1],columns=['r','n','p']); ax.barh(rs['r'],rs['n'],color=C1); ax.set_xlabel('Churned customers'); ax.set_title('Top 10 churn reasons',fontsize=11); save('reasons')
fig,ax=plt.subplots(figsize=(5,4)); h=df[['Tenure Months','Monthly Charges','Total Charges','CLTV','Churn Value']].corr(); im=ax.imshow(h,cmap='RdBu_r',vmin=-1,vmax=1); ax.set_xticks(range(5)); ax.set_yticks(range(5)); ax.set_xticklabels(['Tenure','Monthly','Total','CLTV','Churn'],rotation=30); ax.set_yticklabels(['Tenure','Monthly','Total','CLTV','Churn'])
for i in range(5):
    for j in range(5): ax.text(j,i,f'{h.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8)
plt.colorbar(im); save('corr')

# model
d=df.drop(columns=['CustomerID','Count','Country','State','City','Zip Code','Lat Long','Latitude','Longitude','Churn Label','Churn Score','Churn Reason','CLTV','Tenure Group','Charge Group','RC'])
y=d.pop('Churn Value'); X=pd.get_dummies(d,drop_first=True)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)
sc=StandardScaler().fit(Xtr)
lr=LogisticRegression(max_iter=2000,class_weight='balanced').fit(sc.transform(Xtr),ytr)
rf=RandomForestClassifier(n_estimators=300,max_depth=8,min_samples_leaf=10,class_weight='balanced',random_state=42,n_jobs=-1).fit(Xtr,ytr)
M={}
fig,ax=plt.subplots(figsize=(5,4))
for name,m,xt,col in [('Logistic Regression',lr,sc.transform(Xte),C1),('Random Forest',rf,Xte,C2)]:
    p=m.predict(xt); pr=m.predict_proba(xt)[:,1]
    tn,fp,fn,tp=confusion_matrix(yte,p).ravel()
    M[name]=dict(acc=round(accuracy_score(yte,p)*100,2),prec=round(precision_score(yte,p)*100,2),rec=round(recall_score(yte,p)*100,2),f1=round(f1_score(yte,p)*100,2),auc=round(roc_auc_score(yte,pr),3),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))
    f,t,_=roc_curve(yte,pr); ax.plot(f,t,color=col,label=f"{name} (AUC {M[name]['auc']})")
ax.plot([0,1],[0,1],'k--',lw=0.8); ax.set_xlabel('False positive rate'); ax.set_ylabel('True positive rate'); ax.legend(fontsize=8); ax.set_title('ROC curves',fontsize=11); save('roc')
R['models']=M; R['train_test']=[len(Xtr),len(Xte)]; R['n_features']=X.shape[1]
imp=pd.Series(rf.feature_importances_,index=X.columns).sort_values(ascending=False).head(10)
R['imp']=[[k,round(v,4)] for k,v in imp.items()]
coef=pd.Series(lr.coef_[0],index=X.columns).sort_values()
R['coef_pos']=[[k,round(v,3)] for k,v in coef.tail(5)[::-1].items()]; R['coef_neg']=[[k,round(v,3)] for k,v in coef.head(5).items()]
fig,ax=plt.subplots(figsize=(6.2,3.8)); ax.barh(imp.index[::-1],imp.values[::-1],color=C1); ax.set_title('Top 10 feature importances (Random Forest)',fontsize=11); ax.set_xlabel('Importance'); save('imp')
df.to_csv('clean.csv',index=False)
json.dump(R,open('results.json','w'),indent=1,default=str)
print(json.dumps({k:R[k] for k in ['rows','churned','churn_rate','blank_tc','blank_tc_tenure','mc_share','seg','two_year','m2m_echeck','nosup','city','models','imp','coef_pos','coef_neg','reason_cat','reasons','t_mc','t_ten','avg_mc_churn','avg_mc_stay','avg_ten_churn','avg_ten_stay']},indent=1,default=str))
for c in ['Contract','Internet Service','Payment Method','Tenure Group','Charge Group','Senior Citizen','Tech Support','Online Security','Gender','Dependents','Partner','Paperless Billing']: print(c,tabs[c],chi[c])
