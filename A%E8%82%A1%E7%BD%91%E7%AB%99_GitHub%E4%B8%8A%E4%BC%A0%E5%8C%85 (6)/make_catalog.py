import json
from pathlib import Path
ROOT=Path(__file__).parent
G=[('宏观经济与信用周期','信贷脉冲|信用利差|社融增量|社融存量同比|M1同比|M2同比|M1与M2增速剪刀差|企业中长期贷款|居民中长期贷款|制造业PMI|PMI新订单指数|CPI|PPI|工业企业利润|名义GDP增速|房地产销售及投资','月','https://www.pbc.gov.cn/'),('股债关系与市场估值','沪深300/上证国债归一化比值|股债比历史分位数|股权风险溢价ERP|ERP历史分位数|沪深300股息率－国债收益率|10年期国债收益率|沪深300市盈率TTM|万得全A市盈率TTM|全A市净率及其中位数|全市场破净率|A股总市值/M2|股债比60日均线','日','https://www.wind.com.cn/'),('市场宽度与内部结构','上涨家数占比|下跌家数占比|全市场平均涨跌幅|全市场中位数涨跌幅|平均涨跌幅－中位数涨跌幅|创60日新低股票占比|创60日新高股票占比|站上60日均线股票占比|站上200日均线股票占比|ADL腾落线|Zweig宽度爆发指标|TRIN_额|TRIN_量|上涨股票成交额占比|上涨股票成交量占比|额价差|量价差|全A中位指数','日','https://quote.eastmoney.com/'),('市场资金与量能','A股总成交额|成交额/20日平均成交额|全市场换手率|融资余额|融资净买入额|融资买入额占成交额比例|融资余额/流通市值|股票ETF净申购金额|股票ETF份额变化|宽基ETF净申购|行业ETF净申购|偏股型基金发行规模|新增投资者开户数量|上市公司实际回购金额|重要股东净增减持金额','日','https://data.eastmoney.com/rzrq/total.html'),('股指期货','主力合约涨跌幅|每日成交量|每日名义成交额|未平仓量OI|未平仓量每日变化|期现基差|年化升贴水率|近月与远月合约价差|前20名会员多头持仓|前20名会员空头持仓|会员净持仓变化|IF、IH、IC、IM相对强弱','日','https://www.cffex.com.cn/'),('期权市场','期权总成交量|期权权利金成交额|期权未平仓量|认购期权成交量|认沽期权成交量|成交量PCR|持仓量PCR|隐含波动率IV|隐含波动率历史分位数|隐含波动率期限结构|波动率偏斜Skew|实际波动率HV|IV与HV之差|不同行权价的持仓分布','日','https://www.cffex.com.cn/'),('上市公司盈利与预期','全A净利润同比增速|全A营业收入同比增速|全A净资产收益率ROE|沪深300未来12个月一致预期EPS|分析师盈利预测上调家数|分析师盈利预测下调家数|盈利预期修正指标','周','https://www.wind.com.cn/'),('短线情绪与板块周期','涨停家数|跌停家数|炸板率|连板高度|连板晋级率|昨日涨停股平均收益|昨日连板股平均收益|昨日炸板股平均收益|板块成交额及市场占比|板块涨停家数|板块连板梯队|板块平均及中位数涨跌幅|龙头股成交额及换手率|大盘股与小盘股相对强弱','日','https://quote.eastmoney.com/'),('海外市场与跨境定价','新加坡A50期货|A50期货夜盘涨跌幅|A50期货成交额及持仓量|离岸人民币USDCNH|恒生指数及恒指期货|恒生科技指数及期货|纳斯达克金龙中国指数|ASHR、FXI、KWEB|标普500指数|纳斯达克100指数|VIX恐慌指数|美元指数DXY|美国2年期国债收益率|美国10年期国债收益率|美国高收益债信用利差|美国非农就业数据|美国CPI及核心CPI|国际原油价格|国际黄金价格|国际铜价','日','https://www.tradingview.com/'),('国家政策与流动性','央行降准|央行政策利率调整|LPR变化|央行公开市场净投放|DR007|财政赤字规模|特别国债发行|地方政府专项债发行|中央汇金增持公告|证券基金保险公司互换便利|股票回购增持再贷款|政治局会议|国务院常务会议|证监会重要政策|IPO及再融资规模|美联储利率决议','事件','https://www.gov.cn/')]
A=[]
for g,n,f,u in G:
 for s in n.split('|'): A.append(dict(id=len(A)+1,group=g,name=s,frequency=f,source=u,adapter='待接入'))
assert len(A)==144
for i,f in {2:'日',15:'季',27:'月',58:'月',59:'月',88:'季',89:'季',90:'季',124:'月',125:'月',128:'月',131:'月',132:'日',133:'日',134:'年',135:'月',136:'月',143:'月'}.items(): A[i-1]['frequency']=f
adapters={
'index':[17,18,28,85,108], 'valuation':[19,20,21,23,24,26], 'bond':[2,22], 'macro':[1,3,4,5,6,7,8,9,10,11,12,13,14,15,16,27,131,133],
'breadth':[25,29,30,31,32,33,34,35,38,39,40,41,42,43,44,45,46,47,48,49], 'margin':[50,51,52,53], 'etf':[54,55,56,57], 'futures':list(range(62,74)), 'options':list(range(74,81))+[87], 'short':[95,96,97,98,99,100,101,102], 'overseas':[112,113,114,116,117,118,119,121,122,123,124,125,126,128], 'policy':[129,130,137,138,139,140,141,142,144]}
# Adapters marked only where code actually implements the measure; partial variants explicitly noted.
implemented={'index':[17,18,28,85,108], 'valuation':[19,20,21,23,24,26], 'bond':[2,22], 'macro':[1,3,5,6,7,10,11,12,13,14,15,131,133], 'breadth':[25,29,30,31,32,33,34,35,38,39,40,41,42,43,44,45,46,47,48,49], 'margin':[50,51,52,53], 'etf':[55,56], 'futures':[62,63,64,65,66,67,68,69,73], 'options':[74,75,76,77,78,79,80,87], 'short':[95,96,97,98,99,100,101,102], 'overseas':[112,113,114,116,117,118,119,121,122,123,124,125,126,128]}
for adapter,ids in implemented.items():
 for i in ids:A[i-1]['adapter']=adapter
for i in [4,8,9,16,27,36,37,54,57,58,59,60,61,70,71,72,81,82,83,84,86,88,89,90,91,92,93,94,103,104,105,106,107,109,110,111,115,120,127,129,130,132,134,135,136,137,138,139,140,141,142,143,144]:
 A[i-1]['note']='尚未实现可靠的自动采集或完整口径；保留数据入口，支持授权导入。'
for i,url in {2:'https://yield.chinabond.com.cn/',22:'https://yield.chinabond.com.cn/',19:'https://baifenwei.com/',20:'https://baifenwei.com/',23:'https://legulegu.com/',34:'https://legulegu.com/',35:'https://legulegu.com/',55:'https://www.sse.com.cn/assortment/fund/etf/list/scale/',56:'https://www.sse.com.cn/assortment/fund/etf/list/scale/',74:'https://www.sse.com.cn/assortment/options/date/',75:'https://www.sse.com.cn/assortment/options/date/',76:'https://www.sse.com.cn/assortment/options/date/',77:'https://www.sse.com.cn/assortment/options/date/',78:'https://www.sse.com.cn/assortment/options/date/',79:'https://www.sse.com.cn/assortment/options/date/',80:'https://www.sse.com.cn/assortment/options/date/',109:'https://www.sgx.com/derivatives/products/chinaA50',110:'https://www.sgx.com/derivatives/products/chinaA50',111:'https://www.sgx.com/derivatives/products/chinaA50',121:'https://fred.stlouisfed.org/series/DGS2',122:'https://fred.stlouisfed.org/series/DGS10',123:'https://fred.stlouisfed.org/series/BAMLH0A0HYM2'}.items(): A[i-1]['source']=url
A[0]['frequency']='季';A[0]['note']='季度末信贷脉冲：12个月新增社融/过去四季度名义GDP与去年同期之差；未做月度插值。'
for i in [17,18,28]:A[i-1]['note']='共同基准为2014年11月7日（实际CSV首个共同日），不是2008年原图口径。'
for i in [34,35]:A[i-1]['note']='乐咕乐股新高/新低家数除以同日有效A股样本数；第三方分子与分母覆盖可能不同，标为估算。'
for i in [38,39,46,48]:A[i-1]['note']='需积累连续交易日快照；无完整历史不发信号。'
for i in [55,56]:A[i-1]['note']='指定宽基ETF组合，净申购估算=份额变化×当日单位净值；非国家队买入证明。'
for i in [74,75,76,77,78,79,80,87]:A[i-1]['note']='场内ETF期权按标的展示；中金所指数期权在取得同日合约原始表时补充。'

# Metric-level source navigation; no generic vendor homepages for unsupported measures.
for item in A:
 item['source']=''; item['source_label']='暂无核实的具体公开页面；需授权数据或自行计算。'; item['source_kind']='未核实'
for i in [1]:
 A[i-1]['source']="https://www.etf.cn/indicators/creditImpulse.html"; A[i-1]['source_label']="信贷脉冲专题（第三方口径）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [2,22]:
 A[i-1]['source']="https://valuation.chinabond.com.cn/cbweb-mn/yield_main?locale=zh_CN"; A[i-1]['source_label']="中债收益率曲线：选3年AA+与国债或10年国债"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [3,4,5,6,7,8,9,14,16]:
 A[i-1]['source']="https://data.eastmoney.com/center/macro.html"; A[i-1]['source_label']="经济数据专题：对应统计项目；部分需自行计算"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [10,11]:
 A[i-1]['source']="https://data.eastmoney.com/cjsj/pmi.html"; A[i-1]['source_label']="PMI历史数据；新订单分项需另核实"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [12]:
 A[i-1]['source']="https://data.eastmoney.com/cjsj/cpi.html"; A[i-1]['source_label']="CPI历史数据"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [13]:
 A[i-1]['source']="https://data.eastmoney.com/cjsj/ppi.html"; A[i-1]['source_label']="PPI历史数据"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [15]:
 A[i-1]['source']="https://data.eastmoney.com/cjsj/gdp.html"; A[i-1]['source_label']="GDP历史数据"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [17,18,28]:
 A[i-1]['source']="https://cn.investing.com/indices/csi300-historical-data"; A[i-1]['source_label']="沪深300历史日线（另需国债指数，自行计算）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [19,20,23]:
 A[i-1]['source']="https://baifenwei.com/indicator/equity-bond-spread/hs300/"; A[i-1]['source_label']="沪深300股债利差及估值"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [21,24,25,26,27]:
 A[i-1]['source']="https://jiancaidabai.com/data"; A[i-1]['source_label']="估值数据专题；部分指标口径不同"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [29,30,31,32,33,47,48,49]:
 A[i-1]['source']="https://baifenwei.com/"; A[i-1]['source_label']="A股涨跌分布及量能（首页即数据面板；部分需计算）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [34,35,36,37,38,39]:
 A[i-1]['source']="https://datedata.cn/a/dashboard/"; A[i-1]['source_label']="市场宽度数据面板；具体指标覆盖待确认"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [40,41,42,43,44,45]:
 A[i-1]['source']="https://www.rxdata.vip/doc/market-stats"; A[i-1]['source_label']="TRIN及市场统计说明；实际数据需进入市场统计"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [46]:
 A[i-1]['source']="https://880009.com/"; A[i-1]['source_label']="全A中位指数（与自行复利口径不同）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [50,51,52,53]:
 A[i-1]['source']="https://data.eastmoney.com/rzrq/total.html"; A[i-1]['source_label']="融资融券历史汇总"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [54,55,56,57]:
 A[i-1]['source']="https://www.sse.com.cn/market/funddata/volumn/etfvolumn/"; A[i-1]['source_label']="上交所ETF规模与份额；净申购需计算"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [58]:
 A[i-1]['source']="https://fund.eastmoney.com/data/fundranking.html"; A[i-1]['source_label']="基金排行，非新发规模；仅补充入口"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [60]:
 A[i-1]['source']="https://data.eastmoney.com/gphg/"; A[i-1]['source_label']="股票回购专题"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [62,63,64,65,66,67,68,69,73]:
 A[i-1]['source']="https://www.cffex.com.cn/rtj/"; A[i-1]['source_label']="中金所日统计；基差需配现货"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [70,71,72]:
 A[i-1]['source']="https://www.cffex.com.cn/ccpm/"; A[i-1]['source_label']="中金所成交持仓排名"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [74,75,76,77,78,79,80]:
 A[i-1]['source']="https://star.sse.com.cn/assortment/options/date/"; A[i-1]['source_label']="ETF期权每日统计；股指期权另见中金所"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [81,82,83,84,85,86,87]:
 A[i-1]['source']="https://www.cffex.com.cn/rtj/"; A[i-1]['source_label']="中金所合约行情原始数据；IV等需计算"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [95,96,97,98,99,100,101,102,103,104,105,106,107,108]:
 A[i-1]['source']="https://datedata.cn/a/dashboard/"; A[i-1]['source_label']="短线市场数据面板；部分指标需自行计算"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [109,110,111]:
 A[i-1]['source']="https://www.sgx.com/derivatives/products/chinaA50"; A[i-1]['source_label']="新加坡A50期货产品页（历史成交持仓需交易所统计）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [112]:
 A[i-1]['source']="https://finance.yahoo.com/quote/CNH=X/history/"; A[i-1]['source_label']="离岸人民币历史行情"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [113]:
 A[i-1]['source']="https://finance.yahoo.com/quote/%5EHSI/history/"; A[i-1]['source_label']="恒生指数历史行情（非期货）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [114]:
 A[i-1]['source']="https://finance.yahoo.com/quote/HSTECH.HK/history/"; A[i-1]['source_label']="恒生科技指数历史行情（非期货）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [115]:
 A[i-1]['source']="https://www.tradingview.com/symbols/NASDAQ-HXC/"; A[i-1]['source_label']="纳斯达克金龙指数"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [116]:
 A[i-1]['source']="https://finance.yahoo.com/quote/ASHR/history/"; A[i-1]['source_label']="ASHR历史行情；FXI、KWEB另查"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [117]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/SP500"; A[i-1]['source_label']="标普500历史"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [118]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/NASDAQ100"; A[i-1]['source_label']="纳斯达克100历史"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [119]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/VIXCLS"; A[i-1]['source_label']="VIX历史"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [120]:
 A[i-1]['source']="https://www.tradingview.com/symbols/TVC-DXY/"; A[i-1]['source_label']="美元指数"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [121]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/DGS2"; A[i-1]['source_label']="美国2年期国债收益率"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [122]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/DGS10"; A[i-1]['source_label']="美国10年期国债收益率"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [123]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/BAMLH0A0HYM2"; A[i-1]['source_label']="美国高收益债信用利差"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [124]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/PAYEMS"; A[i-1]['source_label']="非农就业总量；月差为新增"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [125]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/CPIAUCSL"; A[i-1]['source_label']="美国CPI；同比需计算"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [126]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/DCOILWTICO"; A[i-1]['source_label']="WTI原油"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [127]:
 A[i-1]['source']="https://www.tradingview.com/symbols/TVC-GOLD/"; A[i-1]['source_label']="国际黄金"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [128]:
 A[i-1]['source']="https://fred.stlouisfed.org/series/PCOPPUSDM"; A[i-1]['source_label']="国际铜价（月度）"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [131]:
 A[i-1]['source']="https://data.eastmoney.com/center/macro.html"; A[i-1]['source_label']="LPR经济数据入口"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'
for i in [144]:
 A[i-1]['source']="https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"; A[i-1]['source_label']="FOMC决议与会议日程"; A[i-1]['source_kind']='原始数据/专题' if i in [1,2,10,12,13,15,17,19,20,22,23,46,50,51,55,62,63,64,65,70,71,72,74,75,76,77,78,79,80,112,113,117,118,119,121,122,123,124,125,126,128,144] else '相关入口/需计算'

# Verified direct data pages override general navigation.
for i in [29,30,31,32,34,35,36,37,41,95,96,97,98,99,100]:
 A[i-1].update(source='https://www.rxdata.vip/stats',source_label='A股行情统计 · 涨跌幅 / TRIN量 / 市场宽度 / 连板',source_kind='数据专题，按本站口径')
for i in [40,42,43,44,45]:
 A[i-1].update(source='https://www.rxdata.vip/stats',source_label='市场统计参考；本指标精确口径需原始行情自行计算',source_kind='相关入口/需计算')
A[1].update(source='https://lyjdesk.cn/spread-board.html',source_label='信用利差看板 · 选择3年信用债',source_kind='数据专题')
A[55].update(source='https://qihan.ai/dashboard/national-team-etf/',source_label='宽基ETF每日净申购（收盘价估算）',source_kind='第三方不同口径')
A[57].update(source='',source_label='暂无核实的新发偏股基金历史数据页',source_kind='未核实')
(ROOT/'catalog.json').write_text(json.dumps(A,ensure_ascii=False,indent=2),encoding='utf-8')
print('catalog',len(A),'implemented',sum(a['adapter']!='待接入' for a in A))
