import streamlit as st
import pandas as pd
from pathlib import Path
from engine import analyse
from datetime import date
from email.message import EmailMessage
import hashlib
st.set_page_config(page_title='Groww Review Intelligence',page_icon='📊')
st.title('Groww Review Intelligence')
st.caption('Independent educational prototype • Not affiliated with Groww')
st.info('Public reviews only. Do not upload personal or account information. Local simulated tool actions; no email is sent.')
f=st.file_uploader('Upload review CSV (date, review, quote, source)',type='csv')
try:
 df=pd.read_csv(f or Path(__file__).with_name('reviews.csv')).fillna('')
 assert {'date','review','quote','source'}<=set(df.columns)
 d=pd.to_datetime(df.date,errors='coerce'); now=pd.Timestamp.today().normalize(); df=df[(d>=now-pd.Timedelta(weeks=12))&(d<=now)].drop_duplicates(subset=['date','review'])
except Exception:
 st.error('Invalid CSV. Check required columns and dates.'); st.stop()
if df.empty: st.warning('No reviews in the last 12 weeks.'); st.stop()
counts,issue,pulse,explainer,quotes=analyse(df)
st.metric('Reviews analysed',len(df)); st.bar_chart(pd.Series(dict(counts))); st.dataframe(df,hide_index=True)
st.subheader('Weekly product pulse'); st.markdown(pulse); st.download_button('Download pulse',pulse,'weekly_pulse.md')
st.subheader('Fee explainer'); st.markdown(explainer)
for q in quotes: st.caption(q)
key=hashlib.sha256((pulse+explainer+df.to_csv(index=False)).encode()).hexdigest()
st.subheader('Approval gate'); st.caption('Approve the displayed outputs to append a session document and create an unsent email draft. Blocked fee output remains explicitly labelled.')
if st.checkbox('I approve these outputs',key='approve'+key) and st.button('Approve & execute'):
 if key not in st.session_state.get('done',[]):
  entry=f'\n\n## {date.today()}\nTop themes: {counts.most_common(3)}\nFee issue: {issue}\n{pulse}\n\n{explainer}'
  st.session_state['log']=st.session_state.get('log','')+entry
  msg=EmailMessage();msg['Subject']='Weekly Product Pulse + Customer Clarification — Groww';msg.set_content(pulse+'\n\n'+explainer)
  st.session_state['draft']=msg.as_bytes();st.session_state['done']=st.session_state.get('done',[])+[key]
if key in st.session_state.get('done',[]):
 st.success('Simulated document append and draft creation complete. No external action or email send.')
 st.markdown(st.session_state['log']);st.download_button('Download appended notes',st.session_state['log'],'notes.md');st.download_button('Download email draft',st.session_state['draft'],'draft.eml')
