from collections import Counter
import re
from datetime import date
THEMES={'Payments and transfers':r'withdraw|deposit|transfer|refund|payment|balance','Execution and reliability':r'execution|sell|sold|square.off|refresh|lag','Customer support':r'support|ticket|response','Pricing and charges':r'fee|charge|brokerage|exit load','Interface and other':r'.*'}
FEES = {
    'Auto square-off charge': r'square.off.{0,35}(?:fee|charge)|(?:fee|charge).{0,35}square.off',
    'Brokerage': r'brokerage|trading fees?',
    'DP charge': r'\bdp charges?|depository charges?',
    'Exit load': r'exit loads?'
}
SOURCES=['https://groww.in/pricing','https://groww.in/help/stocks%2C-f%26o-%26ipo/searchable/how-much-is-the-brokerage']
FACTS={'Brokerage':['Standard equity brokerage is the lower of ₹20 or 0.1% per executed order.','For small trades the minimum is the lower of ₹5 or 2.5% of trade value.','F&O brokerage is ₹20 per order.','Taxes and other charges may apply.','UPI mandate balance pricing differs; consult the pricing page.']}
def analyse(df):
 counts=Counter(); fees=Counter(); quotes=[]
 for _,r in df.iterrows():
  t=str(r['review']).lower(); theme=next(k for k,p in THEMES.items() if re.search(p,t)); counts[theme]+=1
  for k,p in FEES.items():
   if re.search(p,t): fees[k]+=1
  if str(r.get('quote','')).strip() and len(quotes)<3: quotes.append(str(r['quote'])+' — '+str(r['source']))
 top=counts.most_common(3); issue=fees.most_common(1)[0][0] if fees and fees.most_common(1)[0][1]>=2 else None
 pulse='Weekly Product Pulse — '+str(date.today())+'\n\nSample: '+str(len(df))+' public review records; not representative.\n\nTop themes: '+', '.join(f'{k} ({v})' for k,v in top)+'.\n\nUser quotes:\n'+'\n'.join('- '+q.split(' — ')[0] for q in quotes)+'\n\nObservation: '+(top[0][0]+' leads this sample.' if top else 'No data.')+' Fee issue: '+(issue or 'No recurring explicit fee issue verified.')+'\n\nActions:\n- Improve status visibility for transactions.\n- Investigate the leading complaint with support and engineering.\n- Collect more fee-specific reviews and validate against official pricing.'
 bullets=FACTS.get(issue,[]); explainer='\n'.join('- '+b for b in bullets)+'\n\nSources: '+', '.join(SOURCES)+'\nLast checked: 2026-12-04' if bullets else 'Blocked: insufficient recurring fee evidence or no verified fee-specific knowledge entry. Do not publish a fee explanation.'
 return counts,issue,pulse,explainer,quotes
