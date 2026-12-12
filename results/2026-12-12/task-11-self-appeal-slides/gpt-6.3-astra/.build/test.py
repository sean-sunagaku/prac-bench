import sqlite3, concurrent.futures, threading, os
def reserve(db):
    with sqlite3.connect(db) as c:
        return c.execute("UPDATE event SET seats = seats - 1 WHERE id = 1 AND seats > 0").rowcount
def test(n,k):
    db='.build/check.sqlite'
    with sqlite3.connect(db) as c:
        c.execute('create table if not exists event(id int primary key,seats int)')
        c.execute('replace into event values(1,?)',(n,))
    b=threading.Barrier(k)
    def go(i):
        b.wait()
        return reserve(db)
    with concurrent.futures.ThreadPoolExecutor(k) as e:
        count=sum(e.map(go,range(k)))
    left=c.execute('select seats from event where id=1').fetchone()[0]
    assert count==min(n,k) and left==n-count
    return count,left
for n,k in [(2,1),(0,1),(1,2)]:
    print(n,k,[test(n,k) for _ in range(100 if k==2 else 1)].count((min(n,k),max(n-k,0))))
