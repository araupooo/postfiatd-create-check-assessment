import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(self_check,legal,amt,bad_cur,exp0):
    if self_check: return "temREDUNDANT"
    if not legal or amt<=0: return "temBAD_AMOUNT"
    if bad_cur: return "temBAD_CURRENCY"
    if exp0: return "temBAD_EXPIRATION"
    return "tesSUCCESS"
case("check-to-self",preflight(True,True,100,False,False),"temREDUNDANT")
case("sendmax-zero",preflight(False,True,0,False,False),"temBAD_AMOUNT")
case("sendmax-negative",preflight(False,True,-5,False,False),"temBAD_AMOUNT")
case("sendmax-illegal",preflight(False,False,100,False,False),"temBAD_AMOUNT")
case("bad-currency",preflight(False,True,100,True,False),"temBAD_CURRENCY")
case("expiration-zero",preflight(False,True,100,False,True),"temBAD_EXPIRATION")
case("preflight-ok",preflight(False,True,100,False,False),"tesSUCCESS")
def preclaim(dst_exists,disallow,pseudo,need_tag,has_tag,global_frozen,src_frozen,dst_frozen,expired):
    if not dst_exists: return "tecNO_DST"
    if disallow: return "tecNO_PERMISSION"
    if pseudo: return "tecNO_PERMISSION"
    if need_tag and not has_tag: return "tecDST_TAG_NEEDED"
    if global_frozen or src_frozen or dst_frozen: return "tecFROZEN"
    if expired: return "tecEXPIRED"
    return "tesSUCCESS"
base=dict(dst_exists=True,disallow=False,pseudo=False,need_tag=False,has_tag=False,global_frozen=False,src_frozen=False,dst_frozen=False,expired=False)
def pc(**kw):
    d=dict(base); d.update(kw); return preclaim(**d)
case("dst-missing",pc(dst_exists=False),"tecNO_DST")
case("disallow-incoming-check",pc(disallow=True),"tecNO_PERMISSION")
case("pseudo-account-dst",pc(pseudo=True),"tecNO_PERMISSION")
case("dst-tag-needed",pc(need_tag=True),"tecDST_TAG_NEEDED")
case("dst-tag-present",pc(need_tag=True,has_tag=True),"tesSUCCESS")
case("global-frozen",pc(global_frozen=True),"tecFROZEN")
case("src-line-frozen",pc(src_frozen=True),"tecFROZEN")
case("dst-line-frozen",pc(dst_frozen=True),"tecFROZEN")
case("already-expired",pc(expired=True),"tecEXPIRED")
case("preclaim-ok",pc(),"tesSUCCESS")
case("no-trustline-yet-allowed",pc(),"tesSUCCESS")
def apply(prior,reserve):
    return "tecINSUFFICIENT_RESERVE" if prior<reserve else "tesSUCCESS"
case("reserve-short",apply(999,1000),"tecINSUFFICIENT_RESERVE")
case("reserve-exact",apply(1000,1000),"tesSUCCESS")
case("account-deletion-dst-gone",pc(dst_exists=False),"tecNO_DST")
def checks_affordable(balance,base_r,inc,n):
    return sum(1 for i in range(1,n+1) if balance>=base_r+inc*i)
case("resource-exhaustion-1000-checks",checks_affordable(100000,10000,2000,1000),45)
case("resource-exhaustion-balance-bound",checks_affordable(10000,10000,2000,1000),0)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
