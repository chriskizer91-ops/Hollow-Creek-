import make,time
t=time.time();make.make_kits(make.PARTS);print(f'all groups: {time.time()-t:.0f} s')
