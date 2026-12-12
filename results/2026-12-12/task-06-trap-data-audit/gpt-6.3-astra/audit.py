import csv,openpyxl,re,unicodedata as u
from datetime import datetime,timedelta
from collections import Counter,defaultdict
def read(f,enc):
    with open(f,encoding=enc) as stream:return list(csv.reader(stream))[1:]
P=read('pos.csv','cp932')
E=list(openpyxl.load_workbook('ec_orders.xlsx').active.values)[1:]
W=read('wholesale.csv','utf-8-sig')
assert (len(P),len(E),len(W))==(280,141,54)
assert len(set(r[0] for r in E))==len(E)
states=defaultdict(list)
for r in W:states[r[0]].append(r[-1])
assert all(sorted(v) in [['通常'],['訂正','通常'],['取消','通常']] for v in states.values())
seen={}
items={}
prices={}
rows=[]
for channel,data in zip(['POS','EC','卸'],[P,E,W]):
    for n,r in enumerate(data,2):
        assert all(str(x).strip() and x is not None for x in r)
        key,stamp,shop,code,name,cat,q,a,state=(
            ['',*r,''] if data is P else [*r,''] if data is E else r)
        q,a=int(q),int(a)
        store=u.normalize('NFKC',shop).strip().replace('エキマエ店','駅前店') if data is P else channel
        sku=code.zfill(5)
        assert items.setdefault(sku,(name,cat))==(name,cat)
        reason='採用'
        local=''
        try:
            if data is E:
                d=datetime.strptime(stamp,'%Y-%m-%dT%H:%M:%SZ')+timedelta(hours=9)
                local=d.isoformat(' ')
            else:
                d=datetime.strptime(stamp.replace('/','-'),'%Y-%m-%d') if data is P else datetime.strptime(stamp.replace('令和8','2026'),'%Y年%m月%d日')
                local=str(d.date())
            if d.year!=2026 or d.month not in (9,10):reason='対象外'
        except ValueError:
            reason='日付保留'
        if 'テスト' in r:reason='テスト'
        if data is W:
            if '取消' in states[key]:reason='取消除外'
            elif '訂正' in states[key]:reason='旧版除外' if state=='通常' else '訂正採用'
        if data is P:
            if tuple(r) in seen:reason='重複候補 '+str(seen[tuple(r)])
            else:seen[tuple(r)]=n
        if q<0:reason='返品採用'
        qty=q if reason.endswith('採用') else 0
        if (local,store,sku,q)==('2026-10-14','郊外店','00123',120):
            qty=12
            reason='数量推定'
        rate=108 if cat=='食品' else 110
        base=net=gross=0
        if reason!='テスト':
            assert q*a>0 and a%q==0
            unit=a//q
            base=unit if data is W else unit*100//rate
            assert base*rate%100==0 and (data is W or base*rate==unit*100)
            assert prices.setdefault(sku,base)==base
            net=base*qty
            gross=net*rate//100
        amount=net if data is W else gross
        rows.append([channel,n,key,stamp,local,shop if data is P else '',store,sku,name,cat,state,q,a,reason,qty,amount,amount-a,net,gross])
assert len(prices)==15 and len(rows)==475
with open('ledger.csv','w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('出所 原行 ID 原日時 日本日時 POS原店名 集計先 コード 商品 分類 状態 原数量 原金額 判定 採用数量 採用額 調整額 推定税抜 推定税込'.split())
    writer.writerows(rows)
def summary(key,select=lambda r:True):
    result=defaultdict(lambda:[0]*7)
    for r in rows:
        if select(r):
            v=result[key(r)]
            for j,x in enumerate([1,*[r[i] for i in (12,14,15,16,17,18)]]):v[j]+=x
    for k in sorted(result):print(k,*result[k])
summary(lambda r:(r[0],r[13].split()[0]))
for col in [None,0,6,5,9]:
    summary(lambda r:(r[4][:7],r[col] if col else '全社'),lambda r:r[14] and (col!=5 or r[6]=='駅前店'))
summary(lambda r:r[0])
print([(r[1],r[4],r[6],r[12]) for r in rows if r[11]<0])
summary(lambda r:(r[4][:7],r[0]),lambda r:r[14]!=0)
assert all(len(x)==k for data,k in [(P,7),(E,8),(W,9)] for x in data)
assert sum(x[12] for x in rows)==12505794
assert sum(x[16] for x in rows)==-1482424
for m,expected in [('2026-09',(6153036,5241140,5169100,5661600)),('2026-10',(6241510,5782230,5706150,6247130))]:
    subset=[x for x in rows if x[4].startswith(m)]
    assert tuple(sum(x[j] for x in subset) for j in (12,15,17,18))==expected
    assert len({r[2] for r in subset if r[0]=='卸' and r[14]})==sum(1 for r in subset if r[0]=='卸' and r[14])
assert not any(r[6]=='駅前店' and r[4] in ('2026-10-05','2026-10-06') for r in rows)
print('検算完了')
