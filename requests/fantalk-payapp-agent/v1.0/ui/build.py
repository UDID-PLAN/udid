#!/usr/bin/env python3
"""페이앱 운영센터 화면정의서 원본: 화면 HTML(pages/*.html), spec.json, 정책(notes/*)을 만든다.
사용: python3 ui/build.py 실행 후 레포 루트에서 node tools/build.mjs doc fantalk-payapp-agent v1.0
화면의 판매자 정보는 모두 가공한 예시다."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
W = 1520
def M(n, h, tag='div', cls='', style='', attr=''): return f'<{tag} class="mark in {cls}" data-n="{n}" style="{style}"{attr}><span class="n">{n}</span>{h}</{tag}>'
def c(t, k): return f'<span class="c {k}">{t}</span>'
def b(t, k='', n=None): return M(n, t, 'span', 'btn ' + k) if n else f'<span class="btn {k}">{t}</span>'
RV, AP, WT, AU = '검토필요', '승인대기', '회신대기', '자동처리중'
ST = {RV: 'o', AP: 'k', WT: 'v', AU: 'x'}
OK, NO, B4 = '정산가능', '정산불가', '심사미완료'
INS = {'가입필요': 'o', '만료예정': 'o', '기간만료': 'red', '가입완료': 'k'}
# ───────── 예시 판매자
SURN = '윤서문안홍최배이임강오김조박한남신권양노유하구정'
def S(k, no, rep, addr, joined, stage, st, why, ok, okwhy='', ins='', amt='', exp='', sale='', memo='', by=''):
    return dict(k=k, n=f'판매자{k}', id=f'sample{no:02d}', rep=rep, no=f'123-45-***{no:02d}', tel=f'010-****-00{no:02d}', em=f's{no:02d}****@sample.com', addr=addr, joined=joined, stage=stage, st=st, why=why, ok=ok, okwhy=okwhy, ins=ins, amt=amt, exp=exp, sale=sale, memo=memo, by=by)
D = {x['k']: x for x in [
 S('V',19,'윤*아','서울 마포구 양화로','2026-12-18','서명대기',RV,'장기미회신',NO,B4,memo='다른 이메일로 다시 보냄',by='담당자B · 2026-12-28 09:20'),
 S('U',20,'서*윤','광주 북구 첨단로','2026-12-27','서명대기',RV,'발송실패',NO,B4,memo='이메일 주소 확인 중',by='담당자B · 2026-12-28 09:05'),
 S('W',21,'문*호','서울 송파구 올림픽로','2026-12-27','서명대기',WT,'서명대기',NO,B4),
 S('X',22,'안*정','경기 수원시 광교로','2026-12-26','서명대기',WT,'서명대기',NO,B4,sale='42,000원'),
 S('A',1,'홍*동','서울 강남구 테헤란로','2026-12-18','서류확인',RV,'판독불가',NO,B4,memo='통장 예금주 확인 중',by='담당자B · 2026-12-28 09:42'),
 S('E',5,'최*진','충남 천안시 불당로','2026-12-11','서류확인',RV,'정보불일치',NO,B4,sale='118,000원',memo='사업자번호 다시 확인',by='담당자B · 2026-12-27 14:25'),
 S('N',13,'배*린','서울 영등포구 여의대로','2026-12-20','서류확인',WT,'파일재요청',NO,B4,memo='통장 사본 다시 요청함',by='담당자B · 2026-12-27 11:10'),
 S('M',12,'문*석','대구 수성구 달구벌대로','2026-12-27','서류확인',AU,'AI서류검사',NO,B4),
 S('F',6,'정*우','경기 성남시 판교로','2026-12-15','업종심사',RV,'업종확인',NO,B4,memo='환불 기준 확인 필요',by='담당자A · 2026-12-27 15:02'),
 S('C',3,'이*영','서울 은평구 은평로','2026-12-16','업종심사',AP,'',NO,B4),
 S('K',10,'임*아','강원 춘천시 춘천로','2026-12-14','업종심사',AP,'',NO,B4,sale='86,000원'),
 S('L',11,'서*라','서울 성동구 성수이로','2026-12-26','업종심사',AU,'AI업종조사',NO,B4),
 S('J',9,'강*수','부산 해운대구 센텀로','2026-12-20','보증보험',WT,'동의대기',NO,B4,'가입필요','5,000만 원','',memo='조건 협의 완료',by='담당자A · 2026-12-28 10:05'),
 S('G',7,'오*정','대전 유성구 대학로','2025-08-29','심사완료',RV,'증액필요',NO,'보증보험가입필요','가입필요','1,000만 원','2027-08-30','14,200,000원','2,000만 원으로 협의','담당자C · 2026-12-28 09:40'),
 S('H',8,'윤*호','인천 남동구 인하로','2026-10-17','심사완료',RV,'신규필요',NO,'보증보험가입필요','가입필요','','','7,200,000원','금액 안내함','담당자C · 2026-12-27 17:09'),
 S('B',2,'김*수','서울 서초구 서초대로','2026-01-19','심사완료',RV,'갱신확인',OK,'','만료예정','1,000만 원','2027-01-20','5,310,000원','1월 초 연락 예정','담당자C · 2026-12-26 13:30'),
 S('P',14,'조*현','전북 전주시 효자로','2025-12-19','심사완료',RV,'갱신확인',NO,'보증보험기간만료','기간만료','1,000만 원','2026-12-20','1,310,000원','갱신 의사 확인 중','담당자C · 2026-12-24 10:00'),
 S('D',4,'박*민','인천 연수구 송도대로','2025-11-28','심사완료','','',OK,'','가입완료','3,000만 원','2027-11-30','8,430,000원','간편결제 추가 요청 처리','담당자A · 2026-12-19 16:31'),
 S('Q',15,'한*솔','경남 창원시 원이대로','2025-12-07','심사완료','','',OK,sale='840,000원',memo='보증보험 없이 운영하기로 함',by='담당자C · 2026-12-10 14:20'),
 S('R',16,'남*진','서울 관악구 관악로','2026-12-20','심사완료','','',NO,'심사거절',memo='취급 제한 업종',by='담당자A · 2026-12-22 11:15'),
 S('T',18,'신*우','울산 남구 삼산로','2026-05-01','심사완료','','',NO,'기타: 판매자 요청','가입완료','500만 원','2027-05-02','1,120,000원','1월 중 재개 여부 확인','담당자A · 2026-12-23 16:20')]}
D['N2'] = {**D['N'], 'st': RV, 'why': '정보불일치', 'memo': '', 'by': ''}
AD = ['서울 노원구 동일로','경기 고양시 중앙로','부산 사하구 낙동대로','제주 제주시 연삼로','경북 포항시 중흥로','서울 강서구 공항대로']
def fill(keys, stage, st, why, ok=NO, okwhy=B4, ym='2026-12', n=14, **kw):
    keys = list(keys)
    while len(keys) < n:
        i = 23 + len(D); k = str(i)
        D[k] = S(k, i, SURN[i % len(SURN)] + '*' + SURN[(i*5) % len(SURN)], AD[i % 6], f'{ym}-{26-i%14:02d}', stage, st, why, ok, okwhy, **kw); keys.append(k)
    return keys
def cell(a, sub=''): return f'<span class="e">{a or "-"}</span>' + (f'<span class="sub">{sub}</span>' if sub else '')
# 폭은 디자인시스템 표 토큰(xs 96 · sm 120 · md 160)만 쓰고 최근메모가 남는 폭을 채운다
COLS = [('판매자','sm'),('사업자정보','md'),('연락처 / 주소','md'),('가입일',100),('진행단계',84),('처리상태','sm'),('정산여부','sm'),('보증보험상태','md'),('30일 매출','sm'),('최근메모','')]
def grid(keys, m=None, sel=None):
    m = m or {}; h = '<table><colgroup>' + ('<col style="width:32px">' if sel is not None else '') + ''.join(f'<col style="{f"width:{w}px" if isinstance(w, int) else f"width:var(--col-{w})" if w else ""}">' for _, w in COLS) + '</colgroup><thead><tr>'
    if sel is not None: h += '<th><span class="ck"></span></th>'
    h += ''.join(f'<th{" class=num" if n=="30일 매출" else ""}>{n}</th>' for n, _ in COLS) + '</tr></thead><tbody>'
    def td(k, f, inner, cls=''):
        n = m.get(f + ':' + k); return M(n, inner, 'td', cls) if n else f'<td class="{cls}">{inner}</td>'
    for k in keys:
        r = D[k]
        h += '<tr>' + ('' if sel is None else f'<td><span class="ck {"y" if k in sel else "" if r["st"]==AP else "d"}">{"✓" if k in sel else ""}</span></td>')
        h += td(k,'name',f'<span class="lk">{r["n"]}</span><span class="sub">{r["id"]}</span>') + td(k,'biz',cell(f'{r["n"]} 상호 · {r["rep"]}', r['no'])) + td(k,'tel',cell(r['tel'], r['addr'])) + td(k,'join',r['joined']) + td(k,'stage',r['stage'])
        h += td(k,'st',(c(r['st'], ST[r['st']]) if r['st'] else '-') + (f'<span class="sub">{r["why"]}</span>' if r['why'] else ''))
        h += td(k,'ok',c(r['ok'], 'k' if r['ok']==OK else 'x') + (f'<span class="sub" title="{r["okwhy"]}">{r["okwhy"]}</span>' if r['okwhy'] else ''))
        h += td(k,'ins',(c(r['ins'], INS[r['ins']]) if r['ins'] else '-') + (f'<span class="sub">{" · ".join(x for x in (r["amt"], r["exp"]) if x)}</span>' if r['amt'] else ''))
        h += td(k,'sale',r['sale'] or '-','num') + td(k,'memo',cell(r['memo'], r['by'].split(' · ')[-1])) + '</tr>'
    return h + '</tbody></table>'
TABS = [('전체',''),('서명대기',14),('서류확인',9),('업종심사',14),('보증보험',12),('심사완료','')]
TOT = {'전체':'1,288','서명대기':'31','서류확인':'26','업종심사':'20','보증보험':'27','심사완료':'1,204'}
# 탭에서 쓰지 않는 검색 조건: (처리상태, 정산여부, 보증보험상태). '*'는 조건 전체
OFF = {'전체':((),(),()), '서명대기':((AP,AU),'*','*'), '서류확인':((AP,),'*','*'), '업종심사':((WT,),'*','*'), '보증보험':((AP,),(),('가입완료',)), '심사완료':((AP,),(),())}
def pills(on, *a, off=()): return ''.join(f'<span class="pill{" off" if off=="*" or x in off else " on" if x==on else ""}">{x}</span>' for x in ('전체',)+a)
def shell(main, over=''): return f'''<div class="fit"><div class="app"><div class="top"><b>페이앱 운영센터</b><span class="btn">페이앱 ▾</span><span class="sp"></span><span>담당자A</span><span class="btn">로그아웃</span></div><div class="wrap"><div class="lnb"><div class="on">판매자통합관리</div><div>입금취소관리</div><div>문의</div><div>현황</div><div>설정</div></div><div class="main">{main}</div></div>{over}</div></div>'''
def lst(tab, keys, m=None, sel=None, note=False, over='', pop=''):
    """목록 화면. m: {부위 이름: 번호}"""
    m = m or {}; q = lambda k, h, cls='', st='': M(m[k], h, 'div', cls, st) if k in m else f'<div class="{cls}" style="{st}">{h}</div>'
    tabs = ''.join(f'<span class="t{" on" if t==tab else ""}">{t}{f"<span class=cnt>{n}</span>" if n else ""}</span>' for t, n in TABS)
    f1 = q('date', '<span class="l">가입일</span><span class="inp ph" style="width:116px">시작일</span>~<span class="inp ph" style="width:116px">종료일</span>' + ''.join(f'<span class="btn">{x}</span>' for x in ['당일','3일','일주일','1개월','2개월','3개월','6개월']), 'g')
    f2 = q('st', '<span class="l">처리상태</span>' + pills('전체', RV, AP, WT, AU, off=OFF[tab][0]), 'g')
    f3 = q('ok', '<span class="l a">정산여부</span>' + pills('전체', OK, NO, off=OFF[tab][1]), 'g')
    f4 = q('ins', '<span class="l">보증보험상태</span>' + pills('전체', *INS, off=OFF[tab][2]), 'g')
    f5 = q('q', '<span class="l">검색어</span><span class="inp ph" style="width:360px">판매자명, 아이디, 전화번호, 등록번호</span><span class="btn p">검색</span><span class="btn">초기화</span>', 'g')
    n = q('note', '<b>판매자미확인 3건</b><span>어느 판매자의 계약서인지 확인이 필요합니다.</span><span class="sp"></span><span class="btn">판매자 지정</span>', 'note') if note else ''
    if sel is None: left = f'<span>총 <b>{TOT[tab] if keys else 0}</b>명</span>'
    else: left = q('sel', f'<span>선택 <b style="color:var(--link-deep)">{len(sel)}</b> / 총 <b>{TOT[tab]}</b>명</span><span class="btn p">선택승인</span>', 'g')
    bar = f'<div class="bar">{left}<span class="sp"></span>{q("size", "50개 보기 ▾", "btn")}<div style="position:relative">{q("col", "컬럼 설정", "btn")}{pop}</div></div>'
    return shell(f'<div class="tabs">{q("tabs", tabs, "g", "gap:32px")}<span class="sp"></span>{q("add", "계약서 수동등록", "btn b")}</div><div class="find"><div class="r">{f1}</div><div class="r">{f2}{f3}</div><div class="r">{f4}</div><div class="r">{f5}</div></div>{n}{bar}<div class="scr">{grid(keys, m, sel) if keys else "<div class=none>" + M(m["none"], "데이터가 없습니다.", "span") + "</div>"}</div>{q("page", "<span>‹</span><span class=on>1</span>" + ("<span>2</span><span>3</span>" if keys else "") + "<span>›</span>", "pg")}', over)
BIG, SUB = 1200, 560  # 모달 폭은 두 가지만 쓴다 (알림 360은 .al)
def pop(title, body, foot, w=SUB, cls=''): return f'<div class="dim"><div class="pop {cls}" style="width:{w}px"><div class="hd">{title}<span class="sp"></span><span class="cl">✕</span></div><div class="bd">{body}</div><div class="ft">{foot}</div></div></div>'
def alert(t, n1=1, n2=2, btn='확인'): return f'<div class="dim"><div class="pop al">{M(n1, t, "div", "tx")}<div class="ft">{b("취소","w")}{b(btn,"p w",n2)}</div></div></div>'
def tb(heads, rows, tight=True, on=None):
    h = f'<table class="{"tight" if tight else ""}"><colgroup>' + ''.join(f'<col style="{f"width:{w}px" if w else ""}">' for _, w in heads) + '</colgroup><thead><tr>' + ''.join(f'<th>{t}</th>' for t, _ in heads) + '</tr></thead><tbody>'
    return h + (''.join(f'<tr class="{"on" if i==on else ""}">' + ''.join(f'<td>{x or "-"}</td>' for x in r) + '</tr>' for i, r in enumerate(rows)) or f'<tr><td colspan="{len(heads)}" style="height:80px;text-align:center;color:var(--body)">데이터가 없습니다.</td></tr>') + '</tbody></table>'
def kv(*p, one=False, k3=False): return f'<div class="kv{" o1" if one else " o3" if k3 else ""}">' + ''.join(f'<div>{k}</div><div>{v or "-"}</div>' for k, v in p) + '</div>'
def opt(items, sel, kind='rd'): return '<div class="opt">' + ''.join(f'<div><span class="{kind}{" y" if i in sel else ""}">{"✓" if kind=="ck" and i in sel else ""}</span>{t}</div>' for i, t in enumerate(items)) + '</div>'
# ───────── 판매자 상세 (탭 구성은 모든 단계에서 같고 값만 달라진다)
DT = ['기본정보','계약·서류','업종심사','보증보험','결제·정산','메모·이력']
def sec(title, btns, body, n=None, nb=None):
    bt = f'<span class="g">{btns}</span>' if btns else ''
    if nb: bt = M(nb, btns, 'span', 'g')
    inner = f'<div class="sh"><b>{title}</b><span class="sp"></span>{bt}</div>{body}'
    return M(n, inner) if n else f'<div>{inner}</div>'
def det(k, tab, body, over='', m=None, act='', cls=''):
    r = D[k]; m = m or {}; q = lambda x, h, cls: M(m[x], h, 'div', cls) if x in m else f'<div class="{cls}">{h}</div>'
    v = [r['stage'], (c(r['st'], ST[r['st']]) + ' ' + r['why']) if r['st'] else '-', c(r['ok'], 'k' if r['ok']==OK else 'x') + ' ' + r['okwhy'], (c(r['ins'], INS[r['ins']]) + ' ' + ' · '.join(x for x in (r['amt'], r['exp']) if x)) if r['ins'] else '-']
    s = '<table class="tight"><thead><tr>' + ''.join(f'<th>{x}</th>' for x in ('진행단계','처리상태','정산여부','보증보험상태')) + '</tr></thead><tbody><tr>' + ''.join(f'<td><span class="e">{x}</span></td>' for x in v) + '</tr></tbody></table>'
    tabs = ''.join(f'<span class="t{" on" if t==tab else ""}">{t}</span>' for t in DT)
    modal = f'<div class="dim"><div class="pop det"><div class="hd">{r["n"]}<span class="sub" style="font-weight:400">{r["id"]}</span><span class="sp"></span>{q("nav", "<span class=btn>‹ 이전</span><span class=btn>다음 ›</span>", "g")}<span class="cl">✕</span></div>{q("sum", s, "stt")}<div class="dt">{tabs}</div><div class="bd {cls}">{body}</div><div class="ft">{q("act", act or b("닫기","w"), "g")}</div></div></div>'
    return lst(r['stage'], KEYS[r['stage']], sel=[] if r['stage']=='업종심사' else None, over=modal + over)
def acts(names, on=()): return ''.join(b(t, 'off' if t not in on else 'p' if i==len(names)-1 else '') for i, t in enumerate(names))
KEYS = {'서명대기': fill('WUVX','서명대기',WT,'서명대기'), '서류확인': fill('EANM','서류확인',AU,'AI서류검사'), '업종심사': fill('KFCL','업종심사',AU,'AI업종조사'),
 '보증보험': fill('HGJBP','심사완료',RV,'갱신확인',ok=OK,okwhy='',ym='2026-01',ins='만료예정',amt='1,000만 원',exp='2027-01-25',sale='3,240,000원'), '심사완료': fill('BDQGPRT','심사완료','','',ok=OK,okwhy='',ym='2026-03',sale='1,870,000원')}
P = {}
def A(n, t, *l, **k): return dict(n=n, title=t, lines=list(l), **k)
def go(t, sheet, state=None, label='화면 보기'): return dict(t=t + ' ', go=dict(sheet=sheet, label=label, **({'state': state} if state else {})))
def SCR(id, label, html, *an, fit=W, modal=False, alarm=False):
    P[id] = html; x = dict(icon='modal') if modal else dict(group='알림') if alarm else {}
    return dict(id=id, label=label, **x, html=f'pages/{id}.html', css='ui/pages.css', fit=fit, annotations=list(an))
Q = lambda k, v: dict(k=k, v=v)
def sheet(id, tab, title, path, icon, pc=None, mobile=None, **bl):
    dv = {}
    if pc: dv['pc'] = dict(states=pc)
    if mobile: dv['mobile'] = dict(states=mobile)
    return dict(id=id, tab=tab, title=title, menuPath=path, icon=icon, devices=dv, blocks=bl)
# ═════════ 1. 판매자통합관리 > 목록
CG = [('기본정보',['판매자','사업자정보','연락처 / 주소','가입일','최근 접속일','회원등급','구분','발신번호','이메일','담당자','대표자 연락처','대표 아이디','IP','영중소','라벨','유입처','영업담당자']),
 ('진행·메모',['진행단계','처리상태','정산여부','최근메모','메모 작성자','계약서 발송일시','계약서 접수일시','심사일시','심사 담당자']),
 ('보증보험',['보증보험상태','보증보험 번호','보증금액','보증기간','만료일']),
 ('결제·정산',['30일 매출','30일 결제건수','건당 최대 결제','정산 은행','계좌번호','예금주','정산일','계정 사용','결제 사용','결제수단별 수수료','할부 가능 개월','PG설정'])]
CN = [x for x, _ in COLS]
_ci = lambda t: f'<div><span class="ck {"y" if t in CN else ""}">{"✓" if t in CN else ""}</span>{t}</div>'
colpop = '<div class="cs"><div class="hh">컬럼 설정</div><div class="cb">' + M(2, ''.join(f'<div class="cg"><b>{g}</b>{"".join(map(_ci, l))}</div>' for g, l in ((CG[0][0], CG[0][1][:9]), ('&nbsp;', CG[0][1][9:]), CG[1])) + f'<div class="cg"><b>{CG[2][0]}</b>{"".join(map(_ci, CG[2][1]))}</div><div class="cg"><b>{CG[3][0]}</b>{"".join(map(_ci, CG[3][1]))}</div>', 'div', 'cl2') + M(3, '<b>표시 순서</b>' + ''.join(f'<div>{t}<span class="h">⠿</span></div>' for t in CN), 'div', 'co') + '</div>' + M(4, '<span class="btn">기본값으로</span><span class="btn p">적용</span>', 'div', 'ff') + '</div>'
sh_list = sheet('sl-list','목록','판매자 목록','판매자통합관리','grid',[
 SCR('all','전체', lst('전체', list('VAFJGBPDRQTUEH'), {'tabs':1,'date':2,'st':3,'ok':4,'ins':5,'q':6,'note':7,'size':8,'col':9,'name:A':10,'st:J':11,'ok:G':12,'ins:B':13,'memo:F':14,'add':15,'page':16}, note=True),
  A(1,'단계 탭','누르면 해당 단계의 판매자만 표시합니다. 검색 조건과 컬럼은 모든 탭이 같습니다.','숫자: 해당 탭에서 담당자가 처리할 건수(검토필요 + 승인대기)'),
  A(2,'가입일','시작일과 종료일을 선택하거나 기간 버튼을 누릅니다. 기간 버튼은 오늘을 종료일로 합니다.','기본값: 전체 기간'),
  A(3,'처리상태','전체 / 검토필요 / 승인대기 / 회신대기 / 자동처리중','여러 개 선택할 수 있습니다. 전체를 누르면 나머지 선택을 해제합니다.'),
  A(4,'정산여부','전체 / 정산가능 / 정산불가'),
  A(5,'보증보험상태','전체 / 가입필요 / 만료예정 / 기간만료 / 가입완료'),
  A(6,'검색어','판매자명, 아이디, 전화번호, 등록번호로 검색합니다.','초기화: 모든 검색 조건을 기본값으로 되돌립니다.'),
  A(7,'판매자미확인','누구의 계약서인지 자동으로 찾지 못한 건수입니다. 전체와 서류확인 탭에 표시하고 0건이면 숨깁니다.',go('버튼 - 판매자 지정:','sl-assign')),
  A(8,'목록 개수','10 / 30 / 50 / 100개 보기. 기본값: 50개'),
  A(9,'버튼 - 컬럼 설정',go('표시할 컬럼과 순서를 바꿉니다.','sl-list','col')),
  A(10,'판매자',go('누르면 판매자 상세를 엽니다.','sd-info')),
  A(11,'처리상태','아랫줄 사유는 시스템이 자동으로 표시합니다. 처리할 일이 없으면 하이픈(-)으로 표시합니다.'),
  A(12,'정산여부','정산불가는 아랫줄에 사유를 표시합니다. 심사가 끝나지 않으면 심사미완료입니다.'),
  A(13,'보증보험상태','아랫줄에 보증금액과 만료일을 표시합니다.','보증보험이 필요 없는 판매자는 하이픈(-)으로 표시합니다.'),
  A(14,'최근메모',go('마지막 메모 1건과 작성일시를 표시합니다. 누르면 메모·이력을 엽니다.','sd-memo')),
  A(15,'버튼 - 계약서 수동등록',go('자동으로 접수되지 않은 계약서를 등록합니다.','sl-register')),
  A(16,'페이지 이동','하단에 고정합니다. 목록은 컬럼명을 고정한 채 안에서 스크롤합니다.')),
 SCR('sign','서명대기', lst('서명대기', KEYS['서명대기'], {'st':4,'st:U':1,'st:V':2,'st:W':3}),
  A(1,'발송실패',go('계약서가 나가지 않은 판매자입니다. 이메일을 고쳐 다시 보냅니다.','sd-doc','resend')),
  A(2,'장기미회신','정해진 횟수만큼 재안내해도 서명하지 않은 판매자입니다. 자동 재안내를 멈춥니다.'),
  A(3,'서명대기','판매자 서명을 기다립니다. 서명과 서류 제출이 끝나면 서류확인으로 자동 이동합니다.'),
  A(4,'검색 조건','이 탭에서 쓰지 않는 조건은 비활성됩니다. 승인대기, 자동처리중, 정산여부, 보증보험상태')),
 SCR('doc','서류확인', lst('서류확인', KEYS['서류확인'], {'st':5,'note':1,'st:A':2,'st:N':3,'st:M':4}, note=True),
  A(1,'판매자미확인',go('판매자가 정해지지 않아 목록에는 표시하지 않습니다.','sl-assign')),
  A(2,'판독불가, 정보불일치',go('AI가 판단하지 못한 서류입니다. 담당자가 원본을 보고 확인합니다.','sd-doc')),
  A(3,'파일재요청','잘못된 파일을 판매자에게 다시 요청한 상태입니다.'),
  A(4,'AI서류검사','통과하면 업종심사로 자동 이동합니다.'),
  A(5,'검색 조건','이 탭에서 쓰지 않는 조건은 비활성됩니다. 승인대기, 정산여부, 보증보험상태')),
 SCR('biz','업종심사', lst('업종심사', KEYS['업종심사'], {'st':5,'sel':1,'st:C':2,'st:F':3,'st:L':4}, sel=['C','K']),
  A(1,'선택승인',go('승인대기 판매자만 체크할 수 있습니다. 선택한 판매자가 없으면 버튼이 비활성됩니다.','sl-list','bulk')),
  A(2,'승인대기','AI 업종 조사에서 보증보험이 필요 없다고 판단해 담당자 승인만 남은 판매자입니다.'),
  A(3,'업종확인',go('보증보험이나 거절 여부를 담당자가 판단해야 합니다.','sd-biz')),
  A(4,'AI업종조사','조사가 끝나면 승인대기 또는 검토필요로 바뀝니다.'),
  A(5,'검색 조건','이 탭에서 쓰지 않는 조건은 비활성됩니다. 회신대기, 정산여부, 보증보험상태')),
 SCR('ins','보증보험', lst('보증보험', KEYS['보증보험'], {'st':5,'ins:G':1,'st:J':2,'ins:B':3,'ins:P':4}),
  A(1,'가입필요','보증보험이 없거나 보증금액이 부족한 판매자입니다. 처리상태에 신규필요 / 증액필요로 구분합니다.'),
  A(2,'동의대기','판매자의 SGI 개인정보 동의를 기다립니다.'),
  A(3,'만료예정','정산가능을 유지합니다. 갱신을 안내하고 보증보험을 요청합니다.'),
  A(4,'기간만료',go('담당자가 갱신 또는 미갱신을 정해야 하는 판매자입니다. 처리하면 이 탭에서 사라집니다.','sd-ins','expired')),
  A(5,'검색 조건','이 탭에서 쓰지 않는 조건은 비활성됩니다. 승인대기, 가입완료')),
 SCR('done','심사완료', lst('심사완료', KEYS['심사완료'], {'st':4,'ok:D':1,'ok:R':2,'ok:T':3}),
  A(1,'정산가능','정산이 나가는 판매자입니다.'),
  A(2,'정산불가','사유를 아랫줄에 표시합니다.'),
  A(3,'기타 사유','직접 입력한 내용을 표시합니다. 길면 말줄임하고 마우스를 올리면 전체를 표시합니다.'),
  A(4,'검색 조건','이 탭에서 쓰지 않는 조건은 비활성됩니다. 승인대기')),
 SCR('empty','데이터 없음', lst('서류확인', [], {'none':1}),
  A(1,'문구',dict(t='안내 문구 ',copy='데이터가 없습니다.'),'모든 탭에서 공통으로 사용합니다.')),
 SCR('col','컬럼 설정', lst('전체', list('VAFJGBPDRQTUEH'), {'col':1}, note=True, pop=colpop),
  A(1,'버튼 - 컬럼 설정','누르면 버튼 아래에 열립니다. 바깥을 누르면 저장하지 않고 닫습니다.'),
  A(2,'전체 항목','체크한 항목만 목록에 표시합니다. 판매자는 해제할 수 없습니다.','목록 폭을 넘으면 판매자를 고정하고 가로로 스크롤합니다.'),
  A(3,'표시 순서','체크한 항목을 끌어 순서를 바꿉니다.'),
  A(4,'버튼 - 적용','모든 탭에 똑같이 적용합니다. 기본값으로: 처음 구성으로 되돌립니다.'), modal=True),
 SCR('bulk','선택승인', lst('업종심사', KEYS['업종심사'], sel=['C','K'], over=alert('선택한 2명을 승인하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='선택한 2명을 승인하시겠습니까?')),A(2,'버튼 - 확인','심사완료, 정산가능으로 바뀝니다. 실패한 판매자는 목록에 남기고 건수를 알립니다.'), alarm=True)],
 policyHtml='notes/policy-list.html', flow=[[dict(label='서명대기: 계약서 발송 후 서명과 서류를 받음',sheet='sl-list',state='sign',n=3),dict(label='서류확인: AI가 판단하지 못한 서류 확인',sheet='sl-list',state='doc',n=2),dict(label='업종심사: 승인대기 선택승인',sheet='sl-list',state='biz',n=1),dict(label='보증보험: 필요한 판매자만 진행',sheet='sl-list',state='ins',n=1),dict(label='심사완료: 정산가능 또는 정산불가',sheet='sl-list',state='done',n=1)]],
 questions=[Q('만료예정 기준','만료 **1개월 전**과 **2개월 전** 중 어느 시점부터 표시할지 정해야 합니다.'),Q('보증보험 기준 초과','결제 금액이나 월 매출이 기준을 넘은 판매자를 **자동으로 정산불가**로 바꿀지, **담당자가 확인한 뒤** 바꿀지 정해야 합니다.'),Q('개인정보 표시','전화번호·주소를 **전체 표시**할지 **일부 가림**으로 할지 정해야 합니다.')])
# ═════════ 계약서 수동등록 / 판매자 지정 (서로 다른 팝업)
CAND = [('판매자V','판매자V 상호 · 윤*아','123-45-***19','010-****-0019','서명대기'),('판매자W','판매자W 상호 · 문*호','123-45-***21','010-****-0021','서명대기'),('판매자X','판매자X 상호 · 안*정','123-45-***22','010-****-0022','서명대기'),('판매자A','판매자A 상호 · 홍*동','123-45-***01','010-****-0001','서류확인'),('판매자E','판매자E 상호 · 최*진','123-45-***05','010-****-0005','서류확인'),('판매자D','판매자D 상호 · 박*민','123-45-***04','010-****-0004','심사완료'),('판매자Q','판매자Q 상호 · 한*솔','123-45-***15','010-****-0015','심사완료')]
SH = [('',44),('판매자',90),('사업자정보',0),('등록번호',120),('전화번호',130),('진행단계',90)]
def search(q, total, on, n=None, ns=None, h=212, rows=None):
    s = f'<div class="g" style="width:100%"><span class="inp {"f" if q else "ph"}" style="flex:1">{q or "판매자명, 아이디, 전화번호, 등록번호"}</span><span class="btn p">검색</span></div>'
    t = f'<div class="sub" style="margin:10px 0 6px">검색 결과 {total}명</div><div class="scr" style="margin:0;height:{h}px;flex:none">' + tb(SH, [(f'<span class="rd{" y" if i==on else ""}"></span>',)+x for i, x in enumerate(rows or CAND)], on=on) + '</div>'
    return (M(n, s) if n else s) + (M(ns, t) if ns else t)
radio = lambda opts, on: '<div class="g" style="gap:20px">' + ''.join(f'<span class="g"><span class="rd{" y" if x==on else ""}"></span>{x}</span>' for x in opts) + '</div>'
reg = pop('계약서 수동등록', f'<div class="two" style="grid-template-columns:3fr 2fr"><div><div class="lb">판매자</div>{search("0100", "328", 0, 1, 2, 420)}</div><div style="display:grid;gap:20px;align-content:start">{M(3, "<div class=lb>접수 경로</div>"+radio(["유캔싸인","메일","우편"],"우편"))}{M(4, "<div class=lb>서류 구분</div>"+radio(["계약서 전체","추가 서류"],"계약서 전체"))}' + M(5, '<div class="lb">파일</div><div class="opt"><div><span class="btn">파일 선택</span><span class="sub">PDF, JPG, PNG</span></div><div>계약서_스캔.pdf <span class="sub">4.2MB</span><span class="sp"></span>✕</div><div>통장사본.jpg <span class="sub">1.1MB</span><span class="sp"></span>✕</div></div>') + '</div></div>', b('취소') + b('등록','p',6), BIG)
sh_reg = sheet('sl-register','계약서 수동등록','계약서 수동등록','판매자통합관리 > 계약서 수동등록','doc-check',[SCR('reg','등록', lst('서명대기', KEYS['서명대기'], over=reg),
  A(1,'판매자 검색','2자 이상 입력하고 [검색]을 누릅니다. 전화번호는 4자리 이상 입력해야 합니다.'),
  A(2,'검색 결과','목록 안에서 스크롤하며 20명씩 이어서 불러옵니다. 1명을 선택합니다.','결과가 없으면 “데이터가 없습니다.”를 표시합니다.'),
  A(3,'접수 경로','유캔싸인 / 메일 / 우편 중 하나를 선택합니다.'),
  A(4,'서류 구분','계약서 전체: 계약서와 첨부 서류를 새로 등록합니다.','추가 서류: 접수한 계약서에 파일만 추가합니다.'),
  A(5,'파일','여러 개를 한 번에 올릴 수 있습니다.'),
  A(6,'버튼 - 등록','서류확인의 자동처리중(AI서류검사)으로 이동하고 유캔싸인 재안내를 중단합니다.','접수한 계약서가 이미 있으면 바꿀지 확인합니다. 이전 계약서는 이력에 남습니다.'))],
 policyHtml='notes/policy-register.html', questions=[Q('파일 제한','파일당 최대 용량과 개수를 개발 확인 후 정해야 합니다.')])
def plain(over, h):
    """세부 모달을 띄운 화면은 뒤쪽 모달의 번호를 지운다"""
    return re.sub(r' data-n="\d+"', '', re.sub(r'<span class="n">\d+</span>', '', h)).replace('mark in', '') if over else h
def assign(done, over=''):
    pend = [('2026-12-28 08:51','메일','판매자V 상호',c('판매자V','k') if done else '-'),('2026-12-27 19:12','유캔싸인','판매자E 상호','-'),('2026-12-27 14:30','메일','샘플 상호','-')]
    cur = 1 if done else 0
    left = M(1, '<div class="seg2"><span class="on">미확인 3</span><span>처리완료</span></div><div class="scr" style="margin:0;height:470px">' + tb([('접수일시',140),('접수 경로',84),('계약서 상호',0),('지정할 판매자',108)], pend, on=cur) + '</div>')
    doc = (('상호','판매자E 상호'),('대표자','최*진'),('등록번호','123-45-***05'),('전화번호','010-****-0005')) if done else (('상호','판매자V 상호'),('대표자','윤*아'),('등록번호','123-45-***19'),('전화번호','010-****-0033'))
    right = M(2, '<div class="sh"><b>계약서 정보</b><span class="sp"></span><span class="btn">원본 보기</span>' + b('반려','',5) + '</div>' + kv(*doc)) + f'<div><div class="lb">판매자</div>{search("판매자E", "1", None, 3, 4, 236, CAND[4:5]) if done else search("판매자V", "1", 0, 3, 4, 236, CAND[:1])}</div>'
    ft = f'<span class="sub">지정 {1 if done else 0}건</span><span class="sp"></span>' + b('닫기') + b('저장','p' if done else 'off',6)
    return lst('서류확인', KEYS['서류확인'], note=True, over=plain(over, pop('판매자 지정', f'<div style="display:grid;grid-template-columns:500px 1fr;gap:24px"><div>{left}</div><div style="display:grid;gap:16px;align-content:start">{right}</div></div>', ft, BIG)) + over)
AN = lambda: [A(1,'미확인 계약서','유캔싸인·메일로 들어왔지만 판매자를 자동으로 찾지 못한 계약서입니다. 누르면 오른쪽에 계약서 정보를 표시합니다.','처리완료: 지정하거나 반려한 계약서와 처리자, 처리일시, 반려 사유를 표시합니다.'),
  A(2,'계약서 정보','AI가 계약서에서 읽은 값입니다. 원본 보기를 누르면 새 창으로 엽니다.'),
  A(3,'판매자 검색','계약서의 상호로 먼저 검색해 둡니다. 다른 검색어로 다시 찾을 수 있습니다.'),
  A(4,'검색 결과','판매자를 선택하면 왼쪽 목록의 지정할 판매자에 바로 표시합니다. 저장 전에는 다시 선택해 바꿀 수 있습니다.'),
  A(5,'버튼 - 반려',go('맞는 판매자가 없는 계약서를 종료합니다.','sl-assign','asgrej')),
  A(6,'버튼 - 저장','지정한 계약서를 한 번에 저장합니다. 모달은 닫지 않고, 저장한 계약서는 처리완료로 옮깁니다.','저장하면 해당 판매자의 서류확인으로 이동하고 AI 서류 검사를 시작합니다.')]
sh_asg = sheet('sl-assign','판매자 지정','판매자 지정','판매자통합관리 > 판매자미확인 > 판매자 지정','user-plus',[
 SCR('assign','지정 전', assign(0), *AN()), SCR('assign2','연속 지정', assign(1), A(1,'미확인 계약서','첫 번째 계약서에 판매자V를 지정하고 두 번째 계약서를 선택한 상태입니다. 모달을 닫지 않고 이어서 지정합니다.'), *AN()[1:]),
 SCR('asgrej','반려', assign(0, pop('계약서 반려', M(1, '<div class="lb">사유</div>' + opt(['가입하지 않은 판매자','중복 접수','계약서가 아님','기타'], [0])), b('취소') + b('반려','p',2))),
  A(1,'사유','하나를 선택합니다. 필수입니다. 기타를 선택하면 1~100자를 직접 입력합니다.'),
  A(2,'버튼 - 반려','미확인에서 빼고 처리완료로 옮깁니다. 원본, 사유, 처리자, 처리일시를 남기며 잘못 반려했으면 처리완료에서 다시 지정할 수 있습니다.'), modal=True)],
 policyHtml='notes/policy-assign.html', questions=[Q('반려한 계약서 보관','판매자를 찾지 못한 계약서에도 개인정보가 있어 **보관 기간**을 정해야 합니다.'),Q('반려 사유 목록','선택 항목은 **예시**입니다. 운영팀과 정해야 합니다.')])
# ═════════ 2. 판매자상세
def info(k):
    r = D[k]; fin = r['ok']==OK
    return sec('판매자 정보','',kv(('판매자명',r['n']),('아이디',r['id']),('회원등급','일반판매자'),('구분','개인사업자'),('전화번호',r['tel']),('이메일',r['em']),('가입일',r['joined']),('최근 접속일시','2026-12-28 09:14'),('영중소','일반'),k3=True),1) \
     + sec('사업자 정보','',kv(('상호',r['n']+' 상호'),('대표자',r['rep']),('등록번호',r['no']),('업태 / 업종','도소매 / 의류'),('대표자 연락처',r['tel']),('사업장 주소',r['addr']+' ***'),k3=True),2) \
     + sec('결제 정보','<span class="btn">결제·정산 보기</span>',kv(('30일 매출',r['sale']),('30일 결제건수','24건' if r['sale'] else ''),('건당 최대 결제','220,000원' if r['sale'] else ''),('결제 사용','사용'),('결제수단','신용카드 외 8개'),('할부','12개월'),k3=True),3) \
     + sec('정산 정보','',kv(('정산여부',c(r['ok'],'k' if fin else 'x')),('정산 계좌','샘플은행 123-****-01'),('정산일','D+5'),k3=True),4)
d_info = sheet('sd-info','기본정보','기본정보','판매자통합관리 > 판매자 > 기본정보','user-plus',[SCR('d-info','기본', det('B','기본정보',info('B'),m={'sum':5,'nav':6}),
  A(1,'판매자 정보','가입할 때 입력한 정보입니다.'),A(2,'사업자 정보','개인은 등록번호를 하이픈(-)으로 표시합니다.'),
  A(3,'결제 정보',go('주요 값만 표시합니다. 버튼 - 결제·정산 보기: 결제·정산 탭을 엽니다.','sd-pay')),A(4,'정산 정보','정산여부, 정산 계좌, 정산일을 표시합니다.'),
  A(5,'현재 상태','모든 탭에서 같은 위치에 고정합니다. 칸 폭이 고정되어 있어 사유가 길면 말줄임하고, 마우스를 올리면 전체를 표시합니다.'),A(6,'이전 / 다음','목록의 검색 결과 순서대로 이동합니다.'))], policyHtml='notes/policy-detail.html')
# 계약·서류: 왼쪽 원본, 오른쪽 발송이력 → 제출서류 → 대조 결과, 처리 버튼은 하단에 모은다
HS = [('회차',52),('발송일시',140),('방법',112),('받는 곳',0),('발송자',76),('결과',80)]; HF = [('서류',110),('차수',52),('접수 경로',100),('접수일시',140),('검사결과',0)]
DA = ['계약서 재발송','파일재요청','계약서 수동등록','검토완료']; G = c('일치','k')
def paper(t, *l, hl=None): return f'<div><b>{t}</b>' + ''.join(f'<p{" class=hl" if i==hl else ""}>{x}</p>' for i, x in enumerate(l)) + '</div>'
NP = '<span style="color:var(--body)">데이터가 없습니다.</span>'
def docs(k, send, files, on, pp, cmp, act, m=None, over=''):
    m = m or {}
    left = sec('원본', '<span class="btn">확대</span><span class="btn">회전</span><span class="btn">내려받기</span>' if files else '', f'<div class="paper">{pp}</div>', m.get('paper'))
    right = sec('계약서 발송이력','',f'<div class="box">{tb(HS, send)}</div>',m.get('send')) + sec('제출서류','',f'<div class="box">{tb(HF, files, on=on)}</div>',m.get('file')) + sec('대조 결과','',f'<div class="box">{tb([("항목",84),("계약서",0),("첨부 서류",0),("가입 정보",0),("결과",92),("확인",92)], cmp)}</div>',m.get('cmp'))
    return det(k, '계약·서류', f'<div class="l">{left}</div><div class="r2">{right}</div>', over, m, acts(DA, act), 'dd')
def cmps(k, bad=None, why='', a=None, done=False):
    r = D[k]; no2 = f'123-****-{r["id"][-2:]}'; vals = [('은행','샘플은행'),('계좌번호',no2),('예금주',r['n']),('상호',r['n']+' 상호'),('대표자',r['rep']),('등록번호',r['no'])]
    return [(t, v, (a or '') if t==bad else v, v, c(why,'o') if t==bad else G, '<span class="btn sm">직접확인</span>' if t==bad else '') for t, v in sorted(vals, key=lambda x: x[0]!=bad)]
sd = lambda k, res='서명완료', when='2026-12-18 14:02': [('1회',when,'이메일',D[k]['em'],'시스템',res)]
fs = lambda st, when='2026-12-23 10:20': [(t,'1차','유캔싸인',when,x) for t, x in zip(('계약서','사업자등록증','신분증','통장 사본'), st)]
bank = lambda k, name, hl=2: paper('통장 사본','은행 샘플은행',f'계좌번호 123-****-{D[k]["id"][-2:]}',f'예금주 {name}',hl=hl)
s3 = [('3회','2026-12-28 09:20','이메일','s19****@sample.com','담당자B','미서명'),('2회','2026-12-24 10:00','알림톡, 이메일','010-****-0019','시스템','미서명'),('1회','2026-12-18 14:02','이메일','s19****@sample.com','시스템','미서명')]
docV = lambda m=None, over='': docs('V', s3, [], None, NP, [], DA[:1]+DA[2:3], m, over)
docA = lambda m=None, over='': docs('A', sd('A'), fs((G,G,G,c('판독불가','o'))), 3, bank('A','판*자A'), cmps('A','예금주','판독불가'), DA[:3], m, over)
again = fs((G,G,G,c('판독불가','o'))) + [('통장 사본','2차','판매자 제출','2026-12-28 11:32',c('정보불일치','o'))]
rq = '<div class="opt">' + ''.join(f'<div style="{"display:block;padding:8px 12px" if t=="추가 서류" else ""}"><div class="g" style="width:100%"><span class="ck{" y" if on else ""}">{"✓" if on else ""}</span>{t}<span class="sp"></span>{f"<span class=btn style=min-width:200px;justify-content:space-between>{w}<span>▾</span></span>" if on else ""}</div>{f"<div class=inp style=width:100%;margin-top:8px>{x}</div>" if x else ""}</div>' for t, on, w, x in [('사업자등록증',0,'',''),('신분증',1,'뒷자리 가림 필요',''),('통장 사본',1,'예금주 확인 불가',''),('추가 서류',1,'기타(직접 입력)','통신판매업 신고증이 필요합니다.')]) + '</div>'
P_req = pop('파일재요청', M(1, '<div class="lb">다시 받을 파일</div>'+rq) + M(2, '<div class="lb">보내는 방법</div><div class="g" style="gap:20px"><span class="g"><span class="ck y">✓</span>알림톡 010-****-0001</span><span class="g"><span class="ck y">✓</span>이메일 s01****@sample.com</span></div>'), b('취소') + b('요청','p',3))
P_snd = pop('계약서 재발송', M(1, '<div class="lb">이메일</div><span class="inp f" style="width:100%">s19****@sample.com</span>') + M(2, '<div class="g"><span class="ck y">✓</span>알림톡 함께 보내기 010-****-0019</div>'), b('취소') + b('재발송','p',3))
d_doc = sheet('sd-doc','계약·서류','계약·서류','판매자통합관리 > 판매자 > 계약·서류','doc-check',[
 SCR('d-doc','서류확인·검토필요', docA({'paper':1,'send':2,'file':3,'cmp':4,'act':5}),
  A(1,'원본','제출서류에서 선택한 파일을 표시합니다. 확인이 필요한 첫 번째 파일을 먼저 엽니다.','AI가 읽지 못했거나 값이 다른 위치를 강조합니다.'),
  A(2,'계약서 발송이력','자동 발송과 담당자가 다시 보낸 이력을 모두 표시합니다.'),
  A(3,'제출서류','누르면 왼쪽 원본이 바뀝니다. 다시 받은 파일은 차수를 올려 추가하고 이전 파일은 남깁니다.'),
  A(4,'대조 결과','계약서, 첨부 서류, 가입 정보의 값을 비교합니다. 확인할 항목을 맨 위에 표시하고, AI가 읽지 못한 값은 하이픈(-)으로 표시합니다.','버튼 - 직접확인: 판독불가, 정보불일치 항목에 표시합니다. 담당자가 원본을 보고 누르면 확인한 것으로 처리합니다.'),
  A(5,'처리 버튼',go('버튼 - 계약서 재발송: 계약서 작성이 틀렸을 때 다시 서명받습니다.','sd-doc','resend'),go('버튼 - 파일재요청: 첨부 파일이 잘못됐을 때 해당 파일만 다시 받습니다.','sd-doc','request'),go('버튼 - 계약서 수동등록: 우편·메일로 이미 받은 파일을 담당자가 올립니다.','sl-register'),'버튼 - 검토완료: 확인할 항목이 없으면 활성화되고, 누르면 업종심사로 이동합니다.')),
 SCR('again','서류확인·재제출', docs('N2', sd('N2'), again, 4, bank('N2','배*린'), cmps('N2','예금주','정보불일치','배*린'), DA[:3], {'file':1,'cmp':2}),
  A(1,'제출서류','판매자가 다시 낸 파일을 2차로 추가합니다. AI가 먼저 검사하고, 통과하면 업종심사로 자동 이동합니다.'),
  A(2,'대조 결과','다시 낸 파일도 통과하지 못하면 검토필요로 표시합니다. 담당자가 직접확인 또는 파일재요청을 누릅니다.')),
 SCR('doc-wait','서류확인·회신대기', docs('N', sd('N'), fs((G,G,G,c('재요청','v'))), 3, bank('N','배*린'), cmps('N','예금주','정보불일치','배*린'), DA[:3], {'file':1,'act':2}),
  A(1,'재요청','판매자에게 다시 요청한 파일입니다. 판매자가 제출하면 2차로 추가합니다.'),
  A(2,'처리 버튼','답이 없으면 파일재요청을 다시 보내거나, 메일·우편으로 받은 파일을 계약서 수동등록으로 올립니다.')),
 SCR('doc-auto','서류확인·자동처리중', docs('M', sd('M','서명완료','2026-12-27 16:40'), fs(('검사 중',)*4,'2026-12-28 11:50'), 0, paper('계약서','상호 판매자M 상호','대표자 문*석','등록번호 123-45-***12'), [], (), {'file':1,'act':2}),
  A(1,'제출서류','AI가 서류를 검사하는 동안 검사 중으로 표시합니다. 원본은 볼 수 있습니다.'),A(2,'처리 버튼','검사가 끝날 때까지 비활성됩니다.')),
 SCR('doc-fail','서명대기·검토필요', docV({'send':1,'file':2,'act':3}),
  A(1,'계약서 발송이력','장기미회신: 재안내를 모두 보냈지만 서명하지 않은 판매자입니다.','발송실패: 결과에 발송실패를 표시합니다.'),
  A(2,'제출서류','접수한 서류가 없으면 “데이터가 없습니다.”를 표시합니다.'),
  A(3,'처리 버튼','계약서 재발송과 계약서 수동등록만 활성됩니다.')),
 SCR('doc-sign','서명대기·회신대기', docs('W', sd('W','미서명','2026-12-27 17:20'), [], None, NP, [], DA[:1]+DA[2:3], {'send':1}),
  A(1,'계약서 발송이력','판매자가 서명하면 결과가 서명완료로 바뀌고 제출서류를 표시합니다.')),
 SCR('doc-after','업종심사 이후', docs('D', sd('D','서명완료','2025-11-28 14:02'), fs((G,)*4,'2025-11-29 10:20'), 0, paper('계약서','상호 판매자D 상호','대표자 박*민','등록번호 123-45-***04'), cmps('D'), (), {'act':1}),
  A(1,'처리 버튼','검토를 마친 판매자는 조회만 할 수 있습니다.')),
 SCR('request','파일재요청', docA(None, P_req),
  A(1,'다시 받을 파일','1개 이상 선택하고 파일마다 사유를 고릅니다. AI가 찾은 사유를 기본으로 채웁니다.','기타(직접 입력)를 선택하면 1~100자를 입력합니다. 입력한 내용은 판매자에게 그대로 표시합니다.'),
  A(2,'보내는 방법',go('알림톡과 이메일로 파일 제출 링크를 보냅니다.','sf-send')),
  A(3,'버튼 - 요청','회신대기(파일재요청)로 바뀝니다. 답이 없으면 자동으로 재안내합니다.'), modal=True),
 SCR('resend','계약서 재발송', docV(None, P_snd),
  A(1,'이메일','수정하면 판매자 정보에도 반영합니다.'),A(2,'알림톡 함께 보내기','선택하면 알림톡도 보냅니다.'),
  A(3,'버튼 - 재발송','회신대기(서명대기)로 바뀝니다. 서류확인에서 보내면 서명대기로 돌아가고, 이전 계약서는 이력에 남습니다.'), modal=True)],
 policyHtml='notes/policy-doc.html', flow=[[dict(label='서류별 원본과 대조 결과 확인',sheet='sd-doc',state='d-doc',n=4),dict(label='잘못된 파일을 선택해 파일재요청',sheet='sd-doc',state='request',n=3),dict(label='판매자가 다시 제출한 파일 확인',sheet='sd-doc',state='again',n=2)]],
 questions=[Q('재안내 주기','서명 재안내와 파일재요청 재안내를 **며칠 간격, 최대 몇 회**로 할지 정해야 합니다.'),Q('업종심사 이후 재요청','업종심사 이후에 서류 오류를 발견하면 **서류확인으로 되돌릴지**, 단계를 유지하고 파일만 다시 받을지 정해야 합니다.')])
# 업종심사
BA = ['재심사','거절','보증보험 신청','승인']; NB = ('',)*6
def bizb(ai, src, res=('',)*4, m=None):
    m = m or {}
    return sec('AI 업종조사','',kv(*zip(('판매 상품','판매 채널','운영 기간','사업자 정보','조사 의견','조사일시'), ai)),m.get('ai')) + sec('조사근거','',f'<div class="box">{tb([("구분",140),("내용",0),("확인일시",150),("",90)], [(a,t,w,"<span class=btn>열기</span>") for a,t,w in src])}</div>',m.get('src')) + sec('심사결과','',kv(*zip(('결과','사유','담당자','처리일시'), res)), m.get('res'))
SR = [('홈페이지','https://sample-shop.example','2026-12-27 14:08'),('인스타그램','최근 게시물 2026-12-24','2026-12-27 14:09')]
AF = ('온라인 콘텐츠 정기결제','홈페이지, 인스타그램','약 1년 6개월','가입 정보와 일치','무형 상품, 환불 기준 없음','2026-12-27 14:10')
AC = ('의류','홈페이지, 인스타그램','약 2년','가입 정보와 일치','실물 상품, 위험 요소 없음','2026-12-27 14:10')
biz = lambda k, on, ai, src, res=('',)*4, m=None, over='': det(k,'업종심사',bizb(ai,src,res,m),over,m,acts(BA,on))
RJ = ['취급 제한 업종','서류 허위·위조','판매자 포기','보증보험 가입 불가','기타']
rj = lambda items, n, t: M(n[0], '<div class="lb">사유</div>' + opt(items, [len(items)-1])) + M(n[1], f'<span class="inp f" style="width:100%">{t}</span><div class="sub" style="text-align:right;margin-top:4px">{len(t)} / 100</div>')
d_biz = sheet('sd-biz','업종심사','업종심사','판매자통합관리 > 판매자 > 업종심사','shield',[
 SCR('d-biz','업종심사·검토필요', biz('F',BA[1:],AF,SR,m={'ai':1,'src':2,'res':3,'act':4}),
  A(1,'AI 업종조사','가입 정보와 홈페이지를 AI가 조사한 결과입니다. 보증보험이나 거절 여부를 담당자가 판단합니다.'),A(2,'조사근거','AI가 참고한 페이지입니다. 열기를 누르면 새 창으로 엽니다.'),
  A(3,'심사결과','처리 전에는 하이픈(-)으로 표시합니다.'),
  A(4,'처리 버튼','버튼 - 승인: 심사완료, 정산가능으로 바뀝니다.',go('버튼 - 보증보험 신청: 보증보험으로 이동합니다.','sd-ins','insreq'),go('버튼 - 거절: 심사완료, 정산불가로 바뀝니다.','sd-biz','reject'))),
 SCR('biz-ok','업종심사·승인대기', biz('C',BA[1:],AC,SR,m={'ai':1,'act':2}),
  A(1,'AI 업종조사','AI가 보증보험이 필요 없다고 판단한 판매자입니다.'),A(2,'처리 버튼','승인을 누르면 끝납니다. 목록의 선택승인과 같습니다.','담당자 판단이 AI와 다르면 보증보험 신청 또는 거절을 누릅니다.')),
 SCR('biz-auto','업종심사·자동처리중', biz('L',(),NB,[],m={'ai':1,'act':2}),
  A(1,'AI 업종조사','조사 중에는 값을 하이픈(-)으로 표시합니다. 끝나면 승인대기 또는 검토필요로 바뀝니다.'),A(2,'처리 버튼','조사가 끝날 때까지 비활성됩니다.')),
 SCR('biz-before','업종심사 이전', biz('A',(),NB,[],m={'ai':1}),A(1,'AI 업종조사','서명대기, 서류확인 판매자는 값을 하이픈(-)으로 표시하고 버튼은 모두 비활성됩니다.')),
 SCR('biz-done','심사완료', biz('R',BA[:1],AF[:4]+('취급 제한 업종','2026-12-21 14:10'),[(a,t,w.replace('12-27','12-21')) for a,t,w in SR],('거절','취급 제한 업종','담당자A','2026-12-22 11:15'),m={'res':1,'act':2}),
  A(1,'심사결과','승인, 보증보험 신청, 거절 중 처리한 결과와 사유를 표시합니다.'),A(2,'처리 버튼','재심사만 활성됩니다. 누르면 업종심사로 돌아갑니다.')),
 SCR('reject','심사 거절', biz('F',BA[1:],AF,SR,over=pop('심사 거절', rj(RJ,(1,2),'운영 중단 예정'), b('취소') + b('거절','p',3))),
  A(1,'사유','하나를 선택합니다. 필수입니다.'),A(2,'기타 직접 입력','기타를 선택하면 표시합니다. 1~100자 필수입니다.'),A(3,'버튼 - 거절','심사완료, 정산불가(심사거절)로 바뀝니다. 사유는 판매자에게 자동으로 보내지 않습니다.'), modal=True)],
 policyHtml='notes/policy-biz.html', questions=[Q('거절 사유 목록','선택 항목은 **예시**입니다. 운영팀과 정해야 합니다.'),Q('처리 권한','승인·거절·정산 변경을 **모든 담당자**에게 열지, 담당 업무별로 나눌지 정해야 합니다.')])
# 보증보험
IA = ['미갱신 처리','동의완료 처리','보증보험 신청']
def insb(k, cur, prog, old, on=(), m=None, over=''):
    m = m or {}
    return det(k,'보증보험', sec('보증보험','',kv(*zip(('상태','신청 구분','보증금액','보증기간','만료일','신청 사유'), cur)),m.get('cur')) + sec('진행이력','',f'<div class="box">{tb([("구분",160),("내용",0),("처리자",120),("일시",150)], prog)}</div>',m.get('prog')) + sec('이전 보증보험','',f'<div class="box">{tb([("보증금액",160),("보증기간",120),("만료일",140),("종료 사유",0),("처리자",120)], old)}</div>',m.get('old')), over, m, acts(IA,on))
insP = lambda m=None, over='': insb('P',(c('기간만료','red'),'신규','1,000만 원','1년','2026-12-20',''), [('기간만료','보증보험 기간이 끝났습니다.','시스템','2026-12-20 00:00'),('가입 확인','1,000만 원, 1년','시스템','2025-12-20 11:00')], [], (IA[0],IA[2]), m, over)
d_ins = sheet('sd-ins','보증보험','보증보험','판매자통합관리 > 판매자 > 보증보험','shield',[
 SCR('ins-need','심사완료·신규필요', insb('H',(c('가입필요','o'),'','','','','월 매출 기준 초과'),[('신규필요','월 매출 기준 초과','시스템','2026-12-26 00:10')],[],IA[2:],{'cur':1,'prog':2,'old':3,'act':4}),
  A(1,'보증보험','현재 보증보험 1건을 표시합니다.'),
  A(2,'진행이력','신청, 동의, SGI 회신, 가입 확인을 최신순으로 표시합니다. 가입이 확인되면 심사완료, 정산가능으로 자동 변경합니다.'),
  A(3,'이전 보증보험','갱신했거나 미갱신 처리한 보증보험을 표시합니다.'),
  A(4,'처리 버튼',go('버튼 - 보증보험 신청: 신규 가입, 증액, 갱신을 신청합니다.','sd-ins','insreq'),'버튼 - 동의완료 처리: 회신대기(동의대기)일 때 활성됩니다.',go('버튼 - 미갱신 처리: 만료예정, 기간만료일 때 활성됩니다.','sd-ins','norenew'))),
 SCR('d-ins','보증보험·회신대기', insb('J',(c('가입필요','o'),'신규','5,000만 원','2년','','업종심사에서 신청'),[('동의대기','SGI 개인정보 동의를 기다립니다.','시스템','2026-12-28 10:05'),('보증보험 신청','5,000만 원, 2년','담당자A','2026-12-28 10:05')],[],IA[1:2],{'prog':1,'act':2}),
  A(1,'진행이력','개인과 개인사업자는 SGI 개인정보 동의가 필요합니다. 동의가 끝나면 SGI에 신청서를 보냅니다.'),A(2,'처리 버튼','판매자가 동의했다고 알리면 동의완료 처리를 누릅니다.')),
 SCR('expired','심사완료·기간만료', insP({'cur':1,'act':2}),
  A(1,'보증보험','만료되면 정산불가로 바뀝니다.'),A(2,'처리 버튼','담당자가 매출과 업종을 확인하고 정합니다. 자동으로 처리하지 않습니다.','갱신: 보증보험 신청','보증보험 없이 운영: 미갱신 처리')),
 SCR('ins-on','심사완료·가입완료', insb('D',(c('가입완료','k'),'갱신','3,000만 원','2년','2027-11-30','만료 전 갱신'),[('가입 확인','3,000만 원, 2년','시스템','2025-11-30 11:00'),('SGI 회신','접수 확인','시스템','2025-11-28 15:30'),('보증보험 신청','3,000만 원, 2년','담당자C','2025-11-28 10:05')],[('2,000만 원','1년','2025-11-30','갱신','담당자C')],IA[2:],{'cur':1,'act':2}),
  A(1,'보증보험','가입이 확인되면 보증금액, 보증기간, 만료일을 표시합니다.'),A(2,'처리 버튼','증액이 필요하면 보증보험 신청을 누릅니다.')),
 SCR('d-insnone','해당 없음', insb('A',('',)*6,[],[],(),{'cur':1}),A(1,'보증보험','보증보험이 필요 없거나 심사 전이면 값을 모두 하이픈(-)으로 표시합니다.')),
 SCR('insreq','보증보험 신청', insb('H',(c('가입필요','o'),'','','','','월 매출 기준 초과'),[('신규필요','월 매출 기준 초과','시스템','2026-12-26 00:10')],[],IA[2:],None,pop('보증보험 신청', M(1,'<div class="lb">보증금액</div><span class="inp f" style="width:100%">50,000,000<span class="sp"></span>원</span>') + f'<div class="two">{M(2, "<div class=lb>보증기간</div><span class=inp style=width:100%>2년<span class=sp></span>▾</span>")}{M(3, "<div class=lb>신청자 구분</div><span class=inp style=width:100%>개인사업자<span class=sp></span>▾</span>")}</div>', b('취소') + b('신청','p',4))),
  A(1,'보증금액','직접 입력합니다. 필수입니다.'),A(2,'보증기간','1년 / 2년 / 3년 / 4년 중 선택합니다. 필수입니다.'),A(3,'신청자 구분','개인 / 개인사업자 / 법인. 가입 정보로 먼저 채웁니다.'),A(4,'버튼 - 신청','개인, 개인사업자는 회신대기(동의대기)로 바뀝니다. 법인은 바로 SGI에 신청합니다.'), modal=True),
 SCR('norenew','미갱신 처리', insP(None,alert('보증보험 없이 운영하도록<br>미갱신 처리하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='보증보험 없이 운영하도록 미갱신 처리하시겠습니까?')),A(2,'버튼 - 확인','정산가능으로 바뀌고 보증보험 탭에서 사라집니다. 이전 보증보험에 처리자와 일시를 남깁니다.','이후 매출이 보증보험 기준을 넘으면 가입필요로 다시 표시합니다.'), alarm=True)],
 policyHtml='notes/policy-ins.html', questions=[Q('동의 안내 방법','판매자에게 SGI 동의를 **어떤 방법으로 안내**할지, 동의했다는 사실을 어떻게 확인할지 정해야 합니다.'),Q('동의 유효기간','동의 후 얼마까지 신청에 쓸 수 있는지, 증액·갱신 때 다시 받아야 하는지 **SGI 확인**이 필요합니다.'),Q('법인 동의','법인도 개인정보 동의가 필요한지 **SGI 확인**이 필요합니다.'),Q('사업자번호 없는 개인','SGI 신청에 첨부할 서류를 보증보험 담당자에게 확인해야 합니다.')])
# 결제·정산
FEE = [('신용카드','사용'),('법인카드','불가'),('카드리더',''),('휴대전화(직계약)','안함'),('휴대전화(실물)','안함'),('휴대전화(디지털)','안함'),('등록결제',''),('계좌이체','사용'),('가상계좌','안함'),('네이버페이','사용'),('카카오페이','불가'),('스마일페이','사용'),('위챗페이',''),('애플페이','사용'),('페이코','사용'),('내통장결제','사용'),('토스페이','사용'),('해외카드','')]
def fee(l): return f'<div class="box">{tb([("결제수단",0),("사용여부",84),("수수료",84),("RISK",84),("정산일",84)], [(t,u,"0원" if t=="가상계좌" else "0.00%","" if t in ("가상계좌","계좌이체") else "0.00%","D+5" if t in ("신용카드","계좌이체","가상계좌") or "휴대" in t else "") for t,u in l])}</div>'
def pay(m=None, over=''):
    m = m or {}
    return det('T','결제·정산', sec('정산','',kv(('정산여부',c(NO,'x')),('정산불가 사유','기타: 판매자 요청으로 정산 보류'),('정산 계좌','샘플은행 123-****-18'),('예금주','판매자T'),('최근 변경자','담당자A'),('최근 변경일시','2026-12-23 16:20')),m.get('set')) + sec('매출','',kv(('오늘','0원'),('이번 달','1,020,000원'),('최근 30일','1,120,000원'),('30일 결제건수','24건'),('건당 최대 결제','220,000원'),('조회일시','2026-12-28 09:00'),k3=True),m.get('sale')) + sec('결제수단별 수수료','',f'<div class="two">{fee(FEE[:9])}{fee(FEE[9:])}</div>',m.get('fee')) + sec('정산 변경이력','',f'<div class="box">{tb([("변경 전",150),("변경 후",150),("사유",0),("처리자",120),("일시",150)], [(OK,NO,"기타: 판매자 요청으로 정산 보류","담당자A","2026-12-23 16:20"),(NO,OK,"보증보험 가입 확인","시스템","2026-05-02 11:00")])}</div>',m.get('his')), over, m, acts(['정산 변경'],['정산 변경']))
d_pay = sheet('sd-pay','결제·정산','결제·정산','판매자통합관리 > 판매자 > 결제·정산','bag',[
 SCR('d-pay','기본', pay({'set':1,'sale':2,'fee':3,'his':4,'act':5}),
  A(1,'정산','정산여부와 정산 계좌를 표시합니다.'),A(2,'매출','결제 시스템에서 조회한 값입니다. 조회일시를 함께 표시합니다.'),
  A(3,'결제수단별 수수료','결제수단마다 사용여부, 수수료, RISK, 정산일을 표시합니다. 조회만 할 수 있습니다.','화면의 수치는 예시입니다.'),
  A(4,'정산 변경이력','시스템과 담당자가 바꾼 이력을 모두 표시합니다.'),A(5,'버튼 - 정산 변경',go('심사완료 판매자만 활성됩니다.','sd-pay','settle'))),
 SCR('settle','정산 변경', pay(None,pop('정산 변경', M(1, '<div class="lb">정산여부</div>' + radio([OK,NO],NO)) + rj(['민원 확인','결제 이상 거래','판매자 정보 확인 필요','기타'],(2,3),'판매자 요청으로 정산 보류'), b('취소') + b('저장','p',4))),
  A(1,'정산여부','정산가능을 선택하면 사유를 숨깁니다.'),A(2,'사유','하나를 선택합니다. 필수입니다.'),A(3,'기타 직접 입력','기타를 선택하면 표시합니다. 1~100자 필수입니다. 목록에도 입력한 내용을 표시합니다.'),A(4,'버튼 - 저장','바로 적용하고 변경이력에 남깁니다.'), modal=True)],
 policyHtml='notes/policy-pay.html', questions=[Q('정산 변경 반영','운영센터에서 바꾼 정산여부를 페이앱에 **자동으로 반영**하려면 페이앱 연동이 필요합니다. 연동 전 처리 방법을 정해야 합니다.'),Q('정산불가 사유 목록','선택 항목은 **예시**입니다. 운영팀과 정해야 합니다.')])
memo = sec('메모','',M(1, '<div class="g" style="width:100%"><span class="btn">서류처리 ▾</span><span class="inp ph" style="flex:1">내용을 입력하세요.</span><span class="btn p">등록</span></div>') + '<div style="height:8px"></div>' + M(2, '<div class="box">'+tb([('분류',110),('내용',0),('작성자',120),('일시',150)], [(c('주의','red'),'사업자 통장만 접수 가능','담당자A','2026-12-23 11:05'),('서류처리','통장 예금주 확인 중','담당자B','2026-12-28 09:42'),('통화','계약서 작성 방법 안내함','담당자A','2026-12-22 16:10')])+'</div>')) + sec('자동이력','',M(3, '<div class="box">'+tb([('구분',110),('내용',0),('처리자',120),('일시',150)], [('처리상태','검토필요(판독불가)','시스템','2026-12-23 10:21'),('접수','계약서 접수 (유캔싸인)','시스템','2026-12-23 10:20'),('안내','계약서 재안내 발송','시스템','2026-12-22 09:00'),('안내','계약서 발송','시스템','2026-12-18 14:02'),('가입','가입','판매자','2026-12-18 14:01')])+'</div>'))
d_memo = sheet('sd-memo','메모·이력','메모·이력','판매자통합관리 > 판매자 > 메모·이력','book',[SCR('d-memo','기본', det('A','메모·이력',memo),
  A(1,'메모 작성','분류를 고르고 등록합니다. 판매자와 통화한 내용도 여기에 남깁니다.'),A(2,'메모 목록','최신순이며 주의 메모를 맨 위에 표시합니다. 본인이 쓴 메모만 수정할 수 있습니다.'),A(3,'자동이력','단계 이동, 안내 발송, 정산 변경을 자동으로 기록합니다. 수정할 수 없습니다.'))], policyHtml='notes/policy-detail.html')
# ═════════ 3. 판매자 파일제출
mob = lambda x: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="in2">{x}</div></div></div>'
def card(t, why, f): return f'<div class="card"><div><b>{t}</b><div style="color:var(--warning-deep)">{why}</div></div>' + (f'<div class="opt"><div>{f}<span class="sp"></span>✕</div></div>' if f else '<div class="g"><span class="btn">사진 찍기</span><span class="btn">파일 선택</span></div>') + '</div>'
res = lambda ic, k, t: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="res"><span class="ic {k}">{ic}</span>{M(1, f"<h1>{t}</h1>")}{M(2, "팬톡 문의", "span", "btn w")}</div></div></div>'
files2 = '<div>· 신분증: 뒷자리 가림 필요<br>· 통장 사본: 예금주 확인 불가<br>· 추가 서류: 통신판매업 신고증이 필요합니다.</div>'
talk = f'<div class="fit"><div class="talk"><div class="sub" style="margin-bottom:6px;color:var(--ink)">페이앱</div><div class="bub"><div class="bh">알림톡 도착</div>{M(1, "<b>서류 재제출 안내</b><div>판매자A님, 아래 서류를 다시 제출해 주세요.</div>"+files2, "div", "bt")}{M(2, "서류 제출하기", "div", "bb")}</div></div></div>'
mail = f'<div class="fit"><div class="mail"><div class="mb"><div class="sub">보낸 사람: 페이앱 · 받는 사람: s01****@sample.com</div>{M(1, "<h1 style=font-size:20px;line-height:28px>[페이앱] 서류 재제출 안내</h1><div style=margin-top:12px>판매자A님, 아래 서류를 다시 제출해 주세요.</div><div style=margin-top:12px>"+files2+"</div>")}{M(2, "서류 제출하기", "div", "big")}</div></div></div>'
f_send = sheet('sf-send','안내 발송','파일 제출 안내','판매자 상세 > 계약·서류 > 파일재요청 > 판매자에게 발송','bell',[SCR('mail','이메일', mail,A(1,'본문','알림톡과 같은 내용을 보냅니다.'),A(2,'버튼 - 서류 제출하기',go('파일 제출 페이지를 엽니다.','sf-submit')),fit=960)],
 [SCR('talk','알림톡', talk,A(1,'본문','담당자가 고른 파일과 사유를 모두 표시합니다.'),A(2,'버튼 - 서류 제출하기',go('파일 제출 페이지를 엽니다. 로그인은 필요하지 않습니다.','sf-submit')),fit=390)],
 policyHtml='notes/policy-submit.html', questions=[Q('알림톡 템플릿','알림톡은 문구를 미리 등록하고 승인받아야 합니다. 등록 담당자와 일정을 확인해야 합니다.')])
f_sub = sheet('sf-submit','파일 제출','파일 제출','알림톡·이메일 > 서류 제출하기','phone',None,[
 SCR('one','1개', mob('<h1>서류를 다시 제출해 주세요</h1>' + M(1, card('통장 사본','예금주 확인 불가','통장사본_2.jpg')) + M(2, '제출', 'div', 'big')),A(1,'요청 파일','담당자가 요청한 파일과 사유를 표시합니다. 사진을 찍거나 파일을 선택합니다.'),A(2,'버튼 - 제출','제출하면 서류확인의 자동처리중(AI서류검사)으로 바뀝니다. 실패하면 첨부한 파일을 유지합니다.'),fit=390),
 SCR('many','2개 이상', mob('<h1>서류를 다시 제출해 주세요</h1>' + M(1, card('신분증','뒷자리 가림 필요','신분증.jpg') + '<div style="height:12px"></div>' + card('통장 사본','예금주 확인 불가','')) + M(2, '제출', 'div', 'big off')),A(1,'요청 파일','요청한 파일 수만큼 이어서 표시하고 파일마다 따로 첨부합니다.'),A(2,'버튼 - 제출','모든 파일을 첨부해야 활성화됩니다.'),fit=390),
 SCR('fin','제출 완료', res('✓','','제출이 완료되었습니다.'),A(1,'문구','제출한 링크는 다시 사용할 수 없습니다.'),A(2,'버튼 - 팬톡 문의','팬톡 상담을 엽니다.'),fit=390),
 SCR('expire','링크 만료', res('!','x','만료된 링크입니다.'),A(1,'문구','기한이 지났거나 이미 제출했거나 담당자가 요청을 취소한 경우 표시합니다.'),A(2,'버튼 - 팬톡 문의','팬톡 상담을 엽니다.'),fit=390)],
 policyHtml='notes/policy-submit.html', questions=[Q('링크 사용 기간','파일 제출 링크를 며칠 동안 열어 둘지 정해야 합니다.'),Q('본인 확인','링크만으로 제출하게 할지, 전화번호 뒷자리 등 **간단한 확인**을 추가할지 정해야 합니다.')])
# ═════════ 저장
(R/'pages').mkdir(exist_ok=True); (R/'notes').mkdir(exist_ok=True)
for f in list((R/'pages').glob('*')) + list((R/'notes').glob('*')): f.unlink()
for k, h in P.items(): (R/f'pages/{k}.html').write_text(h, encoding='utf-8')
spec = dict(title='페이앱 운영센터 화면 기획', version='v1.0', date='2026-12-28', revisions=[dict(version='v1.0', date='2026-12-28', reason='-', changes='최초 작성 (판매자통합관리)', author='최수빈', reviewer='-')], chapters=[
 dict(id='overview', title='개요', icon='book', sheets=[dict(id='ov-main', type='document', title='개요', sections=[dict(title='개정이력', kind='revisions', open=True)] + [dict(title=t, kind='html', htmlFile=f'notes/{f}.html', open=True) for t, f in (('업무 흐름','ov-flow'),('처리상태','ov-status'),('정산여부','ov-settle'))])]),
 dict(id='sellers', title='판매자통합관리', icon='grid', sheets=[sh_list, sh_reg, sh_asg]),
 dict(id='detail', title='판매자 상세', icon='layout-split', sheets=[d_info, d_doc, d_biz, d_ins, d_pay, d_memo]),
 dict(id='submit', title='판매자 파일제출', icon='phone', sheets=[f_send, f_sub])])
(R/'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
N = lambda n, t: (R/f'notes/{n}.html').write_text(t, encoding='utf-8')
T = lambda h, rows: '<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table></div>\n'
L = lambda *rows: '<div class="plist">' + ''.join(f'<div class="plist-row"><span class="plist-k">{k}</span><div class="plist-v">{v}</div></div>' for k, v in rows) + '</div>\n'
s = lambda t: f'<strong>{t}</strong>'
N('ov-flow', T(['단계','시스템이 하는 일','담당자가 하는 일','다음 단계'], [
 [s('서명대기'),'계약서 발송, 재안내','발송실패·장기미회신 확인, 메일·우편 계약서 등록','서명과 서류 제출이 끝나면 자동으로 서류확인'],
 [s('서류확인'),'계약서와 판매자 매칭, AI 서류 검사','AI가 판단하지 못한 서류 확인, 파일재요청','검사 통과 또는 검토완료 시 업종심사'],
 [s('업종심사'),'AI 업종 조사','승인, 보증보험 신청, 거절 중 결정','승인·거절은 심사완료, 요청은 보증보험'],
 [s('보증보험')+'<br>필요한 판매자만','동의 안내, SGI 신청, 가입 확인','금액·기간 결정, 동의하지 않은 판매자 확인','가입이 확인되면 자동으로 심사완료'],
 [s('심사완료'),'정산 반영, 보증보험 만료 확인','정산 변경, 갱신·미갱신 결정, 재심사','-']]))
N('ov-status', T(['처리상태','누구 차례','사유 (시스템이 자동 표시)'], [
 [s(RV),'담당자','발송실패, 장기미회신, 판독불가, 정보불일치, 서명자불일치, 업종확인, 조사실패, 신규필요, 증액필요, 갱신확인, 신청오류, 반영실패'],
 [s(AP),'담당자 (승인만 하면 됨)','-'],[s(WT),'판매자','서명대기, 파일재요청, 동의대기'],[s(AU),'시스템, SGI','AI서류검사, AI업종조사, SGI심사중']]))
N('ov-settle', T(['정산여부','기준','사유'], [[s(OK),'업종심사에서 승인했거나 보증보험 가입이 확인된 판매자','-'],[s(NO),'정산이 나가지 않는 판매자','시스템 지정: 심사미완료, 보증보험가입필요, 보증보험기간만료<br>담당자 선택: 심사거절, 민원 확인 등<br>기타: 직접 입력']]))
N('policy-list', L(('공통 구성','검색 조건과 컬럼은 모든 탭이 같습니다. 체크박스와 선택승인은 업종심사에만 표시합니다.'),('쓰지 않는 조건','탭에서 쓰지 않는 검색 조건은 비활성으로 표시합니다. 선택한 조건이 이동한 탭에서 비활성이면 전체로 되돌립니다.'),('일시 표시','일시는 2026-12-31 23:59, 날짜는 2026-12-31 형식으로 표시합니다.'),('탭 이동','단계가 바뀌면 이전 탭에서 사라지고 다음 탭에 표시됩니다.'),('보증보험 탭','이용 중인 판매자에게 보증보험 업무가 생기면 심사완료와 함께 표시하고, 업무가 끝나면 보증보험 탭에서만 사라집니다. 보증보험이 필요 없는 판매자는 표시하지 않습니다.'),('기본 정렬','검토필요·승인대기 → 회신대기 → 자동처리중, 같은 상태에서는 오래된 순'),('빈 값','값이 없는 항목은 하이픈(-)으로 표시합니다.'),('동시 처리','다른 담당자가 먼저 처리했으면 최신 상태를 다시 불러오고 안내합니다.')))
N('policy-register', L(('등록 대상','우편 계약서, 자동으로 들어오지 않은 유캔싸인·메일 계약서'),('유캔싸인 발송 후 접수','가입할 때 유캔싸인을 보냈더라도 메일·우편 계약서를 먼저 받으면 그 계약서로 진행하고 유캔싸인 재안내를 중단합니다.'),('검사','자동 접수와 같은 AI 서류 검사를 거칩니다.'),('기록','접수 경로, 등록한 담당자, 일시를 남깁니다.')))
N('policy-assign', L(('자동 지정','유캔싸인·메일 계약서의 등록번호, 상호, 전화번호, 이메일로 판매자를 찾아 1명이면 자동으로 지정합니다.'),('판매자미확인','일치하는 판매자가 없거나 2명 이상인 계약서입니다.'),('아직 가입하지 않은 판매자','미확인에 두면 이후 가입한 판매자와 자동으로 다시 비교하고, 1명으로 확인되면 지정합니다. 가입하지 않을 계약서는 반려로 종료합니다.'),('기록','지정, 반려한 계약서는 삭제하지 않고 처리완료에서 조회합니다.')))
N('policy-detail', L(('구성','탭과 항목은 모든 단계에서 같습니다. 값이 없으면 하이픈(-), 목록이 비어 있으면 “데이터가 없습니다.”로 표시합니다.'),('버튼','위치를 바꾸거나 숨기지 않고, 쓸 수 없으면 비활성으로 표시합니다.'),('기본 탭','서명대기·서류확인은 계약·서류, 업종심사는 업종심사, 보증보험은 보증보험, 심사완료는 기본정보를 먼저 엽니다.')))
N('policy-doc', T(['상황','버튼','처리'], [
 [s('첨부 파일이 잘못됨')+'<br>흐림, 가림, 다른 서류','파일재요청','판매자에게 해당 파일만 다시 요청합니다. 계약서는 그대로 둡니다.'],
 [s('계약서 작성이 틀림')+'<br>금액, 상호, 서명자','계약서 재발송','새 계약서를 보내 처음부터 다시 서명받습니다. 서명대기로 돌아가고 이전 계약서는 이력에 남습니다.'],
 [s('파일을 이미 받음')+'<br>우편, 메일','계약서 수동등록','판매자에게 요청하지 않고 담당자가 받은 파일을 올립니다.'],
 [s('모두 확인됨'),'검토완료','업종심사로 이동합니다.']]) + L(('대조 결과','계약서, 첨부 서류, 가입 정보의 값이 모두 같으면 일치입니다. 값이 다르면 정보불일치, AI가 값을 읽지 못하면 판독불가입니다.'),('직접확인','정보불일치와 판독불가는 담당자가 원본을 보고 직접확인을 누릅니다. 확인한 담당자와 일시를 남깁니다.'),('자동 요청','AI가 잘못된 파일이라고 확실히 판단하면 파일재요청을 자동으로 보냅니다. 판독불가는 담당자가 먼저 확인합니다.')))
N('policy-biz', L(('승인대기','AI가 보증보험이 필요 없다고 판단해도 담당자가 승인해야 심사완료로 이동합니다.'),('재심사','심사완료 판매자를 업종심사로 되돌리고 정산불가(심사미완료)로 바꿉니다.')))
N('policy-ins', L(('가입 확인','SGI 가입이 확인되면 담당자 승인 없이 심사완료, 정산가능으로 바뀝니다.'),('기간만료','만료되면 정산불가(보증보험기간만료)로 바뀝니다. 갱신과 미갱신은 매출과 관계없이 담당자가 확인하고 정합니다.'),('단계 유지','심사완료 판매자는 증액·갱신을 진행해도 진행단계를 바꾸지 않습니다.')))
N('policy-pay', L(('사유','정산불가로 바꾸려면 사유가 필요합니다.'),('수수료','결제수단마다 다르며 판매자별 설정값을 조회해 표시합니다. 이 화면에서는 수정하지 않습니다.'),('매출','결제 시스템에서 조회한 값과 조회일시를 표시합니다.'),('반영 실패','결제 시스템에 반영되지 않으면 이전 값을 유지하고 검토필요(반영실패)로 표시합니다.')))
N('policy-submit', L(('발송','담당자가 파일재요청을 누르면 알림톡과 이메일로 보냅니다.'),('링크','요청마다 새로 만들고 해당 판매자의 요청 파일만 표시합니다. 제출하면 닫힙니다.')))
print(len(P), '화면')
