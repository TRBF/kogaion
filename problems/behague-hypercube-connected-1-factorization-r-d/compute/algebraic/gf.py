PRIM = {2:0b111,3:0b1011,4:0b10011,5:0b100101,6:0b1000011,7:0b10001001,8:0b100011101,9:0b1000010001,10:0b10000001001}
class GF:
    def __init__(self, m):
        self.m=m; self.q=1<<m; poly=PRIM[m]
        self.exp=[0]*(2*self.q); self.log=[0]*self.q
        x=1
        for i in range(self.q-1):
            self.exp[i]=x; self.log[x]=i
            x<<=1
            if x & self.q: x^=poly
        for i in range(self.q-1, 2*self.q): self.exp[i]=self.exp[i-(self.q-1)]
    def mul(self,a,b):
        if a==0 or b==0: return 0
        return self.exp[self.log[a]+self.log[b]]
    def inv(self,a): return self.exp[(self.q-1-self.log[a])%(self.q-1)]
    def pw(self,a,e):
        if a==0: return 0
        return self.exp[(self.log[a]*e)%(self.q-1)]
