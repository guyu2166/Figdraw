import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from intent import place_legend,first_crossing
import numpy as np
assert first_crossing([0,1,2],[0,2,3],1)==(0,1,.5)
assert first_crossing([0,1,2],[0,np.nan,2],1) is None
assert first_crossing([0,1,2],[5,1,0],3,False)==(0,1,.5)
for j in range(7):
    fig,ax=plt.subplots(figsize=(4,3))
    ax.set(xlim=(0,1),ylim=(0,1))
    if j==0: ax.plot([0,1],[0,1],label='rising')
    if j==1: ax.plot([0,1],[1,0],label='decay')
    if j==2: ax.scatter([.92],[.91],label='clump')
    if j==3: ax.bar([.92],[.98],width=.1,label='bar')
    if j==4: ax.axhline(.92,label='limit')
    if j==5: ax.plot([0,1],[0,0.25],label='line'); ax.text(.92,.91,'K')
    if j==6: ax.fill_between([0,1],[0,0],[1,1],label='full')
    leg,where=place_legend(ax,locations=['upper right','upper left'])
    assert where==['upper left','upper right','upper left','upper left',None,'upper left',None][j],(j,where)
    if not leg: assert ax.get_legend() is None
    plt.close(fig)
print('10 checks passed')
