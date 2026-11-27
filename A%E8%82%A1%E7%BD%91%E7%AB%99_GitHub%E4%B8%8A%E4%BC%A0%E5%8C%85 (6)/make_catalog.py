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
(ROOT/'catalog.json').write_text(json.dumps(A,ensure_ascii=False,indent=2),encoding='utf-8')
print('catalog',len(A),'implemented',sum(a['adapter']!='待接入' for a in A))
