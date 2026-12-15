from zoor.approval import ROOT, lock

if __name__=='__main__':
    print(lock(ROOT/'data_local/hold1.xlsx')['coverage'])
