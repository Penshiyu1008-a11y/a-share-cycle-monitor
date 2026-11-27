"""Daily after-close collection. Data values always carry observation dates and provenance."""
import argparse, datetime as dt, json, math, os, re, sys, traceback, subprocess, time
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent; SITE=ROOT/'site'; STATE=ROOT/'state.json'; CAT=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))
CN=ZoneInfo('Asia/Shanghai'); NOW=dt.datetime.now(CN); TODAY=NOW.date().isoformat(); DAY=NOW.strftime('%Y%m%d')
S=json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'history':{},'attempts':{},'raw':{}}
H=S['history']; RAW=S.setdefault('raw',{}); ATT=S.setdefault('attempts',{}); SRC=''
def date(v):
 s=str(v).strip().replace('年','-').replace('月','').replace('日','')
 if re.fullmatch(r'\d{8}',s):return dt.datetime.strptime(s,'%Y%m%d').date().isoformat()
 if re.fullmatch(r'\d{6}',s):return s[:4]+'-'+s[4:]
 if re.fullmatch(r'\d{4}-\d{1,2}',s):return s[:4]+'-'+s[5:].zfill(2)
 return pd.Timestamp(s).date().isoformat()
def num(v):
 if isinstance(v,str):v=v.replace(',','').replace('%','').strip()
 x=float(v)
 if not math.isfinite(x):raise ValueError('nonfinite')
 return x
def put(i,v,d,u,src,detail='',variant='全市场',quality='实际'):
 try:v=round(num(v),8);d=date(d)
 except (ValueError,TypeError,OverflowError):return False
 if d>TODAY: return False
 a=H.setdefault(str(i),{}).setdefault(variant,[]);r={'date':d,'value':v,'unit':u,'source':src,'detail':detail,'quality':quality}
 if a and a[-1]['date']==d:a[-1]=r
 elif not a or a[-1]['date']<d:a.append(r)
 else:
  k=next((j for j,x in enumerate(a) if x['date']==d),None)
  if k is None:a.append(r);a.sort(key=lambda x:x['date'])
  else:a[k]=r
 return True
def series(i,v='全市场'):return H.get(str(i),{}).get(v,[])
def last(i,v='全市场'):return series(i,v)[-1] if series(i,v) else None
def on(i,d,v='全市场'):return next((x for x in reversed(series(i,v)) if x['date']==d),None)
def col(df,*names):
 for n in names:
  if n in df.columns:return n
 raise ValueError('缺少字段 '+str(names)+' 实际 '+str(list(df.columns)))
def vals(df,*names):return pd.to_numeric(df[col(df,*names)].astype(str).str.replace(',','').str.replace('%',''),errors='coerce')
def median(a):return float(np.median(a))
def save():
 p=STATE.with_suffix('.tmp');p.write_text(json.dumps(S,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8');p.replace(STATE)
def publish():
 out={'generated':NOW.isoformat(timespec='seconds'),'catalog':CAT,'history':H,'attempts':ATT,'index':RAW.get('index',{}),'policy':'所有空白均代表暂无可靠数据；日频数据按真实交易日显示；采集失败保留最后有效值。'}
 txt=json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False);(SITE/'data.js').write_text('window.MONITOR_DATA='+txt+';',encoding='utf-8');(SITE/'snapshot.json').write_text(txt,encoding='utf-8')
def index_math(src):
 a=RAW.get('index',{}); stock=a.get('000300',{});bond=a.get('000012',{});dates=sorted(stock.keys()&bond.keys())
 if not dates:return
 base=RAW.setdefault('base',dates[0]);dates=[d for d in dates if d>=base]
 if base not in stock or base not in bond:raise ValueError('基准日缺失')
 rr=[]
 for d in dates:
  r=(stock[d]/stock[base])/(bond[d]/bond[base]);rr.append(r);put(17,(r-1)*100,d,'%',src,'共同基准 '+base+'，价格指数/国债指数－1；非ERP','全市场')
  put(18,100*sum(x<=r for x in rr)/len(rr),d,'%',src,'截至当日扩展窗口分位；含当日')
  if len(rr)>=60:put(28,(np.mean(rr[-60:])-1)*100,d,'%',src,'归一化相对收益的60日简单均线')
  if len(rr)>=21:
   ret=np.diff(np.log([stock[x] for x in dates[max(0,len(rr)-21):len(rr)]]));put(85,np.std(ret,ddof=1)*math.sqrt(252)*100,d,'%',src,'20日对数收益样本标准差年化','沪深300 HV20')
 # Anchor version displayed separately, never merged with base
 anchor='2026-11-20'
 if anchor in dates:
  for d in dates:
   r=1.126*(stock[d]/stock[anchor])/(bond[d]/bond[anchor]);put(17,(r-1)*100,d,'%',src,'原图11月20日12.6%锚点续算，非2008年精确序列','原图锚点估算','估算')
def seed(stock,bond):
 def read(p):
  df=pd.read_csv(p,encoding='utf-8-sig');return {date(x['日期']):num(x['收盘']) for _,x in df.iterrows()}
 RAW['index']={'000300':read(stock),'000012':read(bond)}; index_math('用户上传的两份历史行情CSV');save();publish()
def ak():
 import akshare as a
 return a
def index():
 a=ak();raw=RAW.setdefault('index',{}); errors=[]
 for code in ['000300','000012','000016','000905','000852']:
  try:
   df=a.index_zh_daily_sina(symbol='sh'+code);ds=col(df,'date','日期');cs=col(df,'close','收盘'); m=raw.setdefault(code,{})
   for _,r in df.iterrows():
    d=date(r[ds]);v=num(r[cs]);
    if d<=TODAY and v>0:m[d]=v
  except Exception as e:errors.append(code+': '+str(e))
 index_math('新浪财经指数日线 / AKShare（历史含上传CSV）')
 if raw.get('000300') and raw.get('000852'):
  for d in sorted(raw['000300'].keys()&raw['000852'].keys())[-250:]:
   dates=sorted(x for x in raw['000300'].keys()&raw['000852'].keys() if x<=d)
   if len(dates)>1:
    p=dates[-2];put(108,100*(raw['000852'][d]/raw['000852'][p]-raw['000300'][d]/raw['000300'][p]),d,'百分点','新浪指数日线','中证1000日收益－沪深300日收益')
 if errors:raise RuntimeError('; '.join(errors))
def trade_dates():
 a=ak();df=a.calendar_trade_date_hist_sina(); dates=sorted({date(v) for v in df[col(df,'trade_date','日期')] if date(v)<=TODAY});return dates
def current_trade():
 dates=trade_dates()
 if not dates:raise ValueError('交易日历为空')
 if dates[-1]==TODAY and NOW.hour<16: return dates[-2]
 return dates[-1]
def breadth():
 a=ak();d=current_trade()
 # Snapshot only if today is a confirmed trade date after close; cannot use current quotes to reconstruct old days.
 if d!=TODAY: return
 df=a.stock_zh_a_spot_em(); pct=vals(df,'涨跌幅'); amt=vals(df,'成交额'); vol=vals(df,'成交量'); valid=pct.notna() & amt.notna() & vol.notna() & (amt>0)
 if valid.sum()<4000:raise ValueError('有效样本低于4000，拒绝发布不完整快照')
 df=df.loc[valid].copy();p=pct[valid];amt=amt[valid];vol=vol[valid]; n=len(p);up=p>0;down=p<0;u=int(up.sum());dn=int(down.sum()); src='东方财富全A行情 / AKShare'; detail=f'沪深京有效成交股票 n={n}，剔除无成交/缺失股票；收盘后快照'
 total=float(amt.sum()); av=float(p.mean());med=float(p.median());pa=u/n*100;pu=u/(u+dn)*100; ad=float(amt[up].sum());dd=float(amt[down].sum());vu=float(vol[up].sum());vd=float(vol[down].sum());a_share=100*ad/total;v_share=100*vu/vol.sum()
 for i,v,unit in [(29,pa,'%'),(30,dn/n*100,'%'),(31,av,'%'),(32,med,'%'),(33,av-med,'百分点'),(42,a_share,'%'),(43,v_share,'%'),(44,a_share-pa,'百分点'),(45,v_share-pa,'百分点'),(47,total/1e8,'亿元')]:put(i,v,d,unit,src,detail)
 if ad>0 and dd>0 and dn>0:put(40,(u/dn)/(ad/dd),d,'倍',src,detail+'；上涨/下跌家数比÷上涨/下跌成交额比')
 if vu>0 and vd>0 and dn>0:put(41,(u/dn)/(vu/vd),d,'倍',src,detail+'；涨跌成交量比')
 try:
  pb=vals(df,'市净率');put(25,pb.dropna().median(),d,'倍',src,'有效个股PB中位数（不等于加权PB）','个股中位数')
 except:pass
 try:
  cap=vals(df,'流通市值'); assert cap.notna().mean()>.98;RAW.setdefault('floatcap',{})[d]=float(cap.sum());put(49,total/cap.sum()*100,d,'%',src,'成交额/有效样本流通市值（金额换手率）')
 except:pass
 RAW.setdefault('breadth',{})[d]={'up':u,'down':dn,'n':n,'ratio':pu,'median':med}
 # Only use contiguous trade days; don't mislabel cumulative data after a gap.
 calendar=[x for x in trade_dates() if x<=d]; q=RAW['breadth']; days=[]
 for t in reversed(calendar):
  if t not in q:break
  days.append(t)
 days.reverse()
 adl=0;level=1;ema=None;past=[]
 for t in days:
  b=q[t];adl+=b['up']-b['down'];level*=1+b['median']/100;ema=b['ratio'] if ema is None else ema*9/11+b['ratio']*2/11;past.append(ema)
  put(38,adl,t,'家',src,'自连续快照首日'+days[0]+'累计上涨减下跌家数')
  put(46,level,t,'指数',src,'自'+days[0]+'中位数日收益复利累计；非通达信880009官方指数','自建中位指数')
  if len(past)>=10:put(39,ema,t,'%',src,'上涨/(上涨+下跌)的10日EMA；40→61.5为待回测规则')
 hist=series(47); recent=[on(47,t) for t in calendar[-20:]]
 if len(recent)==20 and all(recent):put(48,total/1e8/(sum(r['value'] for r in recent)/20),d,'倍',src,'含当天的20日均值')
 # new lows use separate vendor count, approximate coverage matching.
 try:
  h=a.stock_a_high_low_statistics(symbol='all')
 except TypeError:h=a.stock_a_high_low_statistics(market='all')
 h=h.loc[h[col(h,'date','日期')].map(date)==d];assert len(h)>0,'新高新低未发布当日'
 for i,c in [(34,'low60'),(35,'high60')]:put(i,num(h.iloc[0][c])/n*100,d,'%','乐咕乐股新高新低家数 / AKShare + 东方财富有效样本','分子与分母样本可能不一致；估算','全市场','估算')
def latest_df(df,*cols):
 dc=col(df,'日期','date','时间','统计时间','月份','统计月份','交易日期','交易日','报告期');q=df.copy();q['_d']=q[dc].map(date);q=q[q['_d']<=TODAY].sort_values('_d');assert len(q)>0,'无有效日期';r=q.iloc[-1];return r,r['_d']
def bond():
 a=ak();df=a.bond_china_yield(start_date=(NOW-dt.timedelta(days=12)).strftime('%Y%m%d'),end_date=DAY); dc=col(df,'日期','date');name=col(df,'曲线名称');df=df.copy();df['_d']=df[dc].map(date);g=df[df[name]=='中债国债收益率曲线'];assert len(g),'国债曲线不存在';c=df[df[name].str.contains('中短期票据.*AA\\+',regex=True,na=False)]
 for _,r in g.iterrows():put(22,r['10年'],r['_d'],'%','中债收益率曲线 / AKShare','10年国债到期收益率')
 for d in sorted(set(g['_d'])&set(c['_d'])):
  x=g[g['_d']==d].iloc[0];y=c[c['_d']==d].iloc[0];put(2,num(y['3年'])-num(x['3年']),d,'百分点','中债收益率曲线 / AKShare','AA+中短期票据3年－国债3年')
 if c.empty:raise ValueError('AA+中短期票据曲线缺失')
def valuation():
 a=ak();errors=[]
 for i,sym,indicator in [(23,'沪深300','市盈率'),(24,'万得全A','市盈率'),(21,'沪深300','股息率')]:
  try:
   df=a.index_value_hist_funddb(symbol=sym,indicator=indicator);dc=col(df,'日期','date');vc=col(df,indicator,'value','数值');
   for _,r in df.iterrows():
    d=date(r[dc]);v=num(r[vc]);
    if i==21:
     b=on(22,d)
     if b:put(i,v-b['value'],d,'百分点','基金估值数据库 / AKShare + 中债','股息率－同日10Y国债收益率')
    else:put(i,v,d,'倍','基金估值数据库 / AKShare','供应商市盈率口径；TTM待核对','供应商PE')
  except Exception as e:errors.append(str(i)+': '+str(e))
 try:
  df=a.stock_a_below_net_asset_statistics(symbol='全部A股');dc=col(df,'date','日期');vc=col(df,'below_net_asset_ratio');
  for _,r in df.iterrows():put(26,num(r[vc])*100,r[dc],'%','乐咕乐股 / AKShare','破净家数/供应商股票样本')
 except Exception as e:errors.append(str(e))
 # ERP not calculated from PE unless the TTM definition is explicitly known. Expose proxy as such.
 for p in series(23,'供应商PE'):
  b=on(22,p['date'])
  if b and p['value']>0:put(19,100/p['value']-b['value'],p['date'],'百分点','同日供应商PE及中债','盈利收益率减10Y国债；PE口径待确认','供应商PE代理','估算')
 rr=[]
 for r in series(19,'供应商PE代理'):
  rr.append(r['value']);
  if len(rr)>=20:put(20,100*sum(v<=r['value'] for v in rr)/len(rr),r['date'],'%','ERP代理历史','扩展窗口；仅同日匹配数据','供应商PE代理','估算')
 if errors:raise RuntimeError('; '.join(errors))
def macro():
 a=ak();errors=[]
 # Series use explicit named columns or single '今值'; no guessing values by column position.
 for i,fn,columns,unit in [(3,'macro_china_social_financing',('社会融资规模增量','社会融资规模增量(亿元)'),'亿元'),(5,'macro_china_money_supply_em',('货币(M1)同比增长','货币（M1）同比增长','M1同比增长','货币(M1)同比'),'%' ),(6,'macro_china_money_supply_em',('货币和准货币(M2)同比增长','货币和准货币（广义货币M2）同比增长','货币和准货币(广义货币M2)同比增长','M2同比增长'),'%'),(10,'macro_china_pmi',('制造业-指数',),'指数'),(11,'macro_china_pmi',('制造业-新订单指数','新订单指数'),'%'),(12,'macro_china_cpi',('全国-同比增长',),'%'),(13,'macro_china_ppi',('当月同比增长','当月同比',),'%'),(14,'macro_china_industrial_profit_yoy',('今值',),'%'),(131,'interest_rate_lpr_em',('LPR1Y','LPR1Y报价'),'%')]:
  try:
   df=getattr(a,fn)();dc=col(df,'日期','date','统计时间','月份','时间','报告期','TRADE_DATE');vc=col(df,*columns); 
   for _,r in df.iterrows():
    d=date(r[dc]); d=d[:7] if i in [3,5,6,10,11,12,13,14] else d
    put(i,r[vc],d,unit,'AKShare '+fn,'按供应商日期或统计月份保存；不重复生成日频数据')
  except Exception as e:errors.append(f'{i}: {e}')
 try:
  df=a.macro_china_gdp();qc=col(df,'季度','时间','日期');vc=col(df,'国内生产总值-绝对值','国内生产总值-绝对值(亿元)'); qs={}
  for _,r in df.iterrows():
   t=str(r[qc]); m=re.search(r'(\d{4}).*?第?([一二三四1234])(?:季|季度)',t)
   if m:
    q=int(m[2]) if m[2].isdigit() else '一二三四'.index(m[2])+1;qs[pd.Period(f'{m[1]}Q{q}',freq='Q')]=num(r[vc])
  assert len(qs)>8,'GDP累计季度字段未确认'
  g={}
  for q,v in qs.items():
   if q.quarter==1:g[q]=v
   elif q-1 in qs:g[q]=v-qs[q-1]
  f={pd.Period(x['date'][:7],freq='M'):x['value'] for x in series(3)}; ratios={}
  for q in sorted(g):
   if all(q-k in g for k in range(4)):
    trailing=sum(g[q-k] for k in range(4));m=q.asfreq('M',how='end')
    if trailing>0 and all(m-k in f for k in range(12)):ratios[q]=sum(f[m-k] for k in range(12))/trailing*100
    if all(q-k in g for k in range(8)):
     prev=sum(g[q-k] for k in range(4,8))
     if prev>0:put(15,(trailing/prev-1)*100,q.end_time.date(),'%','东方财富名义GDP / AKShare','过去四季度现价GDP同比')
   if q in ratios and q-4 in ratios:put(1,ratios[q]-ratios[q-4],q.end_time.date(),'百分点','社融增量 + 东方财富现价GDP / AKShare','过去12个月新增社融/过去四季度现价GDP，再减上年同期；季度末版，非月度插值','季度末信贷脉冲')
 except Exception as e:errors.append('1/15: '+str(e))
 for x in series(5):
  y=on(6,x['date']);
  if y:put(7,x['value']-y['value'],x['date'],'百分点','M1/M2同比派生','M1同比－M2同比')
 try:
  df=a.interest_rate_interbank_em(market='中国银行间同业拆借市场',symbol='DR',indicator='7天');dc=col(df,'报告日','日期');vc=col(df,'利率');
  for _,r in df.tail(300).iterrows():put(133,r[vc],r[dc],'%','银行间回购利率 / AKShare','DR007；以供应商字段为准')
 except Exception as e:errors.append(f'133: {e}')
 if errors:raise RuntimeError('; '.join(errors))
def margin():
 a=ak();ds=trade_dates();err=[]
 # Latest published same day on both exchanges; not total including BSE.
 st=ds[-12].replace('-','');ed=ds[-1].replace('-',''); sh=a.stock_margin_sse(start_date=st,end_date=ed);sdc=col(sh,'信用交易日期','日期','交易日期');sh=sh.copy();sh['_d']=sh[sdc].map(date)
 for d in ds[-5:]:
  try:
   sx=sh[sh['_d']==d];assert len(sx)==1,'沪市未发布或重复';sz=a.stock_margin_szse(date=d.replace('-',''));assert len(sz)==1,'深市未发布或重复';r=sx.iloc[0];z=sz.iloc[0]
   bal=num(r[col(sh,'融资余额')])+num(z[col(sz,'融资余额')])*1e8;buy=num(r[col(sh,'融资买入额')])+num(z[col(sz,'融资买入额')])*1e8;src='上交所+深交所融资融券汇总 / AKShare';put(50,bal/1e8,d,'亿元',src,'沪深两市，不含北交所','沪深两市');
   prev=series(50,'沪深两市');prev=[x for x in prev if x['date']<d];p=ds[ds.index(d)-1]
   if prev and prev[-1]['date']==p:put(51,bal/1e8-prev[-1]['value'],d,'亿元',src,'融资余额变化近似净买入（可能有调整）','沪深两市','估算')
   x=on(47,d)
   if x:put(52,buy/(x['value']*1e8)*100,d,'%',src,'沪深融资买入/沪深京全市场成交额，范围不同','代理','估算')
   c=RAW.get('floatcap',{}).get(d)
   if c:put(53,bal/c*100,d,'%',src,'沪深融资余额/沪深京有效样本流通市值，范围不同','代理','估算')
  except Exception as e:err.append(d+': '+str(e))
 if err:raise RuntimeError('; '.join(err))
def etf():
 a=ak();ds=trade_dates();d=current_trade();prev=ds[ds.index(d)-1]; codes=['510300','510310','510330','159919','510050','510500','512100']; allrows={};errs=[]
 for t in [prev,d]:
  try:
   sh=a.fund_etf_scale_sse(date=t.replace('-',''));sz=a.fund_scale_daily_szse(start_date=t.replace('-',''),end_date=t.replace('-',''),symbol='ETF');rows={}
   # SSE reports ten-thousand shares in published table; SZSE reports shares. Validate scale before net flow.
   for df,scale in [(sh,10000),(sz,1)]:
    for _,r in df.iterrows():
     code=str(r['基金代码']).zfill(6)
     if code in codes:rows[code]=num(r['基金份额'])*scale
   allrows[t]=rows
  except Exception as e:errs.append(t+': '+str(e))
 for code in codes:
  try:
   p=allrows[prev][code];q=allrows[d][code];assert p>0 and q>0 and abs(q/p-1)<.5,'份额异常或拆分待核验';put(55,(q-p)/1e8,d,'亿份','沪深交易所基金份额 / AKShare','当日减上一交易日，SSE万份转份；需核对供应商单位',code,'估算');
   nav=a.fund_etf_fund_info_em(fund=code,start_date=d.replace('-',''),end_date=d.replace('-',''));dc=col(nav,'净值日期','日期');v=nav[nav[dc].map(date)==d];assert len(v)==1,'当日NAV未发布';put(56,(q-p)*num(v.iloc[0]['单位净值'])/1e8,d,'亿元','沪深交易所份额 + 基金单位净值','净申购估算，不等于国家队买入',code,'估算')
  except Exception as e:errs.append(code+': '+str(e))
 r=[on(56,d,c) for c in codes]
 if all(r):put(56,sum(x['value'] for x in r),d,'亿元','沪深交易所份额+NAV','七只指定宽基ETF合计，非全市场','七只合计','估算')
 if errs:raise RuntimeError('; '.join(errs))
def futures():
 a=ak();d=current_trade();ds=trade_dates();prev=ds[ds.index(d)-1];df=a.futures_daily(start_date=prev.replace('-',''),end_date=d.replace('-',''),market='CFFEX');df=df.copy();df['_d']=df['date'].map(date);df['symbol']=df['symbol'].astype(str).str.upper();src='中金所每日行情 / AKShare'; raw=RAW.get('index',{});errors=[]; mainrets={}
 for p,code,m in [('IF','000300',300),('IH','000016',300),('IC','000905',200),('IM','000852',200)]:
  try:
   x=df[(df['_d']==d)&df['symbol'].str.fullmatch(p+r'\d{4}')].copy();y=df[(df['_d']==prev)&df['symbol'].str.fullmatch(p+r'\d{4}')].copy();assert len(x)>0,'当日合约缺失';x=x.sort_values('volume',ascending=False);r=x.iloc[0];c=num(r['close']);oi=vals(x,'open_interest').sum();v=vals(x,'volume').sum();put(63,v,d,'手',src,'全月份合约合计',p);put(65,oi,d,'手',src,'全月份合约合计',p)
   # turnover source may be in different units; approximate with close×contracts×multiplier explicitly
   put(64,(vals(x,'close')*vals(x,'volume')).sum()*m/1e8,d,'亿元',src,'各合约收盘价×成交量×合约乘数，估算名义成交额',p,'估算')
   if len(y):
    put(66,oi-vals(y,'open_interest').sum(),d,'手',src,'全部合约OI与前交易日差',p);lastc=y[y['symbol']==r['symbol']];
    if len(lastc)==1:
     ret=100*(c/num(lastc.iloc[0]['close'])-1);put(62,ret,d,'%',src,'以当日成交量最大合约为主力；同一合约收盘涨跌',p);mainrets[p]=ret
   spot=raw.get(code,{}).get(d)
   if spot:
    put(67,c-spot,d,'点',src+' + 新浪现货指数','主力期货收盘－现货收盘',p)
    # third Friday, holidays may shift expiry; annualized marked estimate.
    year=2000+int(r['symbol'][-4:-2]);month=int(r['symbol'][-2:]);first=dt.date(year,month,1);exp=first+dt.timedelta(days=(4-first.weekday())%7+14);remain=(exp-dt.date.fromisoformat(d)).days
    if remain>0:put(68,(c/spot-1)*365/remain*100,d,'%',src,'主力基差/现货×365/剩余自然日；第三周五估算到期日',p,'估算')
   near=x.sort_values('symbol');
   if len(near)>1:put(69,num(near.iloc[1]['close'])-num(near.iloc[0]['close']),d,'点',src,'次近月－最近月',p)
  except Exception as e:errors.append(p+': '+str(e))
 if 'IM' in mainrets and 'IF' in mainrets:put(73,mainrets['IM']-mainrets['IF'],d,'百分点',src,'IM主力同合约日涨幅－IF主力同合约日涨幅','IM－IF')
 if errors:raise RuntimeError('; '.join(errors))
def options():
 a=ak();d=current_trade();errors=[];src='沪深交易所期权每日统计 / AKShare'
 for ex,fn in [('SSE','option_daily_stats_sse'),('SZSE','option_daily_stats_szse')]:
  try:
   df=getattr(a,fn)(date=d.replace('-',''));assert len(df)>0,'当日未发布'
   for _,r in df.iterrows():
    code=str(r['合约标的代码']);v=code+' '+str(r['合约标的名称']);call=num(r['认购成交量']);p=num(r['认沽成交量']);co=num(r['未平仓认购合约数']);po=num(r['未平仓认沽合约数']);
    for i,x in [(74,call+p),(76,co+po),(77,call),(78,p)]:put(i,x,d,'张',src,'按标的，不汇总不同期权',v)
    if call:put(79,p/call,d,'倍',src,'认沽成交量/认购成交量',v)
    if co:put(80,po/co,d,'倍',src,'认沽OI/认购OI',v)
    if '总成交额' in r:put(75,num(r['总成交额'])/10000,d,'亿元',src,'上交所权利金成交额（万元转亿元）',v)
  except Exception as e:errors.append(ex+': '+str(e))
 # CFFEX daily table may include option contracts; only use exact contract codes with complete fields.
 try:
  df=a.futures_daily(start_date=d.replace('-',''),end_date=d.replace('-',''),market='CFFEX');df['symbol']=df['symbol'].astype(str).str.upper().str.replace('-','',regex=False)
  for p in ['IO','HO','MO']:
   x=df[df['symbol'].str.fullmatch(p+r'\d{4}[CP]\d+(\.\d+)?')];
   if x.empty:continue
   call=x[x['symbol'].str.contains(r'\dC')];putt=x[x['symbol'].str.contains(r'\dP')];assert len(call) and len(putt);cv=vals(call,'volume').sum();pv=vals(putt,'volume').sum();co=vals(call,'open_interest').sum();po=vals(putt,'open_interest').sum();s='中金所每日行情 / AKShare';
   for i,v in [(74,cv+pv),(76,co+po),(77,cv),(78,pv)]:put(i,v,d,'张',s,'全到期月份合计',p)
   if cv:put(79,pv/cv,d,'倍',s,'成交量PCR',p)
   if co:put(80,po/co,d,'倍',s,'持仓量PCR',p)
   for _,r in x.iterrows():put(87,r['open_interest'],d,'张',s,'单合约行权价及期限见合约名',r['symbol'])
 except Exception as e:errors.append('CFFEX: '+str(e))
 if errors:raise RuntimeError('; '.join(errors))
def short():
 a=ak();d=current_trade();ds=trade_dates();prev=ds[ds.index(d)-1];src='东方财富涨停、跌停、炸板股池 / AKShare';day=d.replace('-','');z=a.stock_zt_pool_em(date=day);b=a.stock_zt_pool_zbgc_em(date=day);f=a.stock_zt_pool_dtgc_em(date=day)
 for i,df in [(95,z),(96,f)]:put(i,len(df),d,'家',src,'按供应商股池定义')
 if len(z)+len(b):put(97,len(b)/(len(z)+len(b))*100,d,'%',src,'炸板家数/(封板+炸板家数)')
 if len(z):put(98,vals(z,'连板数').max(),d,'板',src,'最高连板数')
 if d!=TODAY:return
 pz=a.stock_zt_pool_em(date=prev.replace('-',''));pb=a.stock_zt_pool_zbgc_em(date=prev.replace('-',''));q=a.stock_zh_a_spot_em();q=q.copy();q['代码']=q['代码'].astype(str).str.zfill(6);q['_p']=vals(q,'涨跌幅');pzc=set(pz['代码'].astype(str).str.zfill(6));pbc=set(pb['代码'].astype(str).str.zfill(6));zc=set(z['代码'].astype(str).str.zfill(6));con=set(pz.loc[vals(pz,'连板数')>=2,'代码'].astype(str).str.zfill(6));
 if pzc:put(99,len(pzc&zc)/len(pzc)*100,d,'%',src,'昨日涨停今日再次涨停比例')
 for i,codes in [(100,pzc),(101,con),(102,pbc)]:
  v=q.loc[q['代码'].isin(codes),'_p'].dropna()
  if len(v) and len(v)>=len(codes)*.95:put(i,v.mean(),d,'%',src,'昨日对应股池今日平均涨跌幅')
def overseas():
 import requests,io
 errors=[]
 for i,code,unit,factor in [(117,'SP500','点',1),(118,'NASDAQ100','点',1),(119,'VIXCLS','点',1),(121,'DGS2','%',1),(122,'DGS10','%',1),(123,'BAMLH0A0HYM2','百分点',1),(124,'PAYEMS','千人',1),(125,'CPIAUCSL','指数',1),(125,'CPILFESL','指数',1),(126,'DCOILWTICO','美元/桶',1),(128,'PCOPPUSDM','美元/吨',1)]:
  try:
   u='https://fred.stlouisfed.org/graph/fredgraph.csv';res=requests.get(u,params={'id':code,'cosd':'2020-01-01'},timeout=20);res.raise_for_status();df=pd.read_csv(io.StringIO(res.text));assert code in df;df[code]=pd.to_numeric(df[code],errors='coerce');df=df.dropna(subset=[code]);
   if i==124:df[code]=df[code].diff();unit='千人/月';
   if i==125:df[code]=df[code].pct_change(12)*100;unit='%';
   for _,r in df.tail(700).iterrows():put(i,r[code],r.iloc[0],unit,'FRED '+code,'美国非农为月度就业人数变化；CPI同比用FRED季调指数计算；按真实观测日期',code)
  except Exception as e:errors.append(code+': '+str(e))
 try:
  import yfinance as yf
  for i,t in [(112,'CNH=X'),(113,'^HSI'),(114,'HSTECH.HK'),(116,'ASHR'),(116,'FXI'),(116,'KWEB')]:
   try:
    x=yf.Ticker(t).history(period='1mo',auto_adjust=False);assert len(x),'无数据';
    for d,r in x.iloc[:-1].iterrows():put(i,r['Close'],d.date(),'点' if i in [113,114] else ('CNH/USD' if i==112 else '美元'),'Yahoo Finance '+t,'仅保存非最后一根日线，避免未收盘值；延迟报价',t)
   except Exception as e:errors.append(t+': '+str(e))
 except Exception as e:errors.append(str(e))
 if errors:raise RuntimeError('; '.join(errors))
TASKS={'index':index,'breadth':breadth,'bond':bond,'valuation':valuation,'macro':macro,'margin':margin,'etf':etf,'futures':futures,'options':options,'short':short,'overseas':overseas}
def run_task(name):
 try:TASKS[name]();ATT[name]={'at':NOW.isoformat(timespec='seconds'),'status':'完成（有数据才更新）'}
 except Exception as e:ATT[name]={'at':NOW.isoformat(timespec='seconds'),'status':'部分成功或失败','error':str(e)[:900]};print(name,':',str(e),flush=True)
 finally:save()
def main():
 global ATT
 p=argparse.ArgumentParser();p.add_argument('--seed',nargs=2);p.add_argument('--task',choices=TASKS);p.add_argument('--publish',action='store_true');p.add_argument('--force',action='store_true');p.add_argument('--import-file');args=p.parse_args()
 if args.seed:seed(*args.seed);return
 if args.publish:publish();return
 if args.import_file:
  df=pd.read_csv(args.import_file,encoding='utf-8-sig').fillna('');
  for _,r in df.iterrows():
   i=int(r['id']);assert 1<=i<=144;put(i,r['value'],r['date'],r['unit'],r['source'],str(r.get('detail','授权数据导入')),str(r.get('variant','全市场')),'导入')
  save();publish();return
 if args.task:run_task(args.task);return
 # Each task is isolated, timeout prevents stalled provider from blocking remaining jobs.
 for name in TASKS:
  # Macro releases arrive on different days: check every day, but only store publication periods.
  if not args.force and ATT.get(name,{}).get('at','')[:10]==TODAY and '失败' not in ATT[name].get('status',''):continue
  try:subprocess.run([sys.executable,__file__,'--task',name],timeout=180,check=True)
  except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as e:
   if STATE.exists():S.clear();S.update(json.loads(STATE.read_text(encoding='utf-8')))
   S.setdefault('attempts',{})[name]={'at':NOW.isoformat(),'status':'失败','error':str(e)[:500]};save()
  if STATE.exists():
   fresh=json.loads(STATE.read_text(encoding='utf-8'));S.clear();S.update(fresh);ATT=S['attempts']
 # Read final state in a clean process so all subtask results are visible.
 subprocess.run([sys.executable,__file__,'--publish'],check=True)
if __name__=='__main__':main()
