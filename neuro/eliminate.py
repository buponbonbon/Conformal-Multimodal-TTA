from policy import *
with (out/'cells.csv').open('w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow(['name','models','cap']+header+['pair_possible','common_possible','real_winner'])
 for name,scores,Z,y,orders in tables(True):
    @lru_cache(None)
    def beat(i,j):
        return truth(scores[i],scores[j],Z,caps,True)
    for k in [2,5,10,20]:
        winners=np.zeros((len(caps),M),int)
        separate=np.zeros(len(caps),int)
        common=separate.copy()
        for i in range(k):
            possible=np.ones((len(caps),M),bool)
            marginal=np.ones(len(caps),bool)
            for j in range(k):
                if i==j:continue
                t=beat(i,j)
                possible&=t
                marginal&=t.any(1)
                if not marginal.any():break
            assert not ((winners!=0)&possible).any()
            winners[possible]=i+1
            common+=possible.any(1);separate+=marginal
        actual=sum(int(x)<<i for i,x in enumerate(y))
        for h,r in enumerate(caps):
            T=winners[h]
            assert common[h]<=separate[h]
            w.writerow([name,k,r]+evaluate(T,y,orders)+[separate[h],common[h],int(T[actual]>0)])
        file.flush()
