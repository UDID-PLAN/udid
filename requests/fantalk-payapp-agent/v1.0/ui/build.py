#!/usr/bin/env python3
"""페이앱 운영센터 화면정의서 원본: 화면 HTML(pages/*.html), spec.json, 정책(notes/*)을 만든다.
사용: python3 ui/build.py 실행 후 레포 루트에서 node tools/build.mjs doc fantalk-payapp-agent v1.0
화면의 판매자 정보는 모두 가공한 예시다."""
import json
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
 S('V',19,'윤*아','서울 마포구 양화로','2026-12-18','서명대기',RV,'장기미회신',NO,B4,memo='다른 이메일로 다시 보냄',by='담당자B · 12-28 09:20'),
 S('U',20,'서*윤','광주 북구 첨단로','2026-12-27','서명대기',RV,'발송실패',NO,B4,memo='이메일 주소 확인 중',by='담당자B · 12-28 09:05'),
 S('W',21,'문*호','서울 송파구 올림픽로','2026-12-27','서명대기',WT,'서명대기',NO,B4),
 S('X',22,'안*정','경기 수원시 광교로','2026-12-26','서명대기',WT,'서명대기',NO,B4,sale='42,000원'),
 S('A',1,'홍*동','서울 강남구 테헤란로','2026-12-18','서류확인',RV,'판독불가',NO,B4,memo='통장 예금주 확인 중',by='담당자B · 12-28 09:42'),
 S('E',5,'최*진','충남 천안시 불당로','2026-12-11','서류확인',RV,'정보불일치',NO,B4,sale='118,000원',memo='사업자번호 다시 확인',by='담당자B · 12-27 14:25'),
 S('N',13,'배*린','서울 영등포구 여의대로','2026-12-20','서류확인',WT,'파일재요청',NO,B4,memo='통장 사본 다시 요청함',by='담당자B · 12-27 11:10'),
 S('M',12,'문*석','대구 수성구 달구벌대로','2026-12-27','서류확인',AU,'AI서류검사',NO,B4),
 S('F',6,'정*우','경기 성남시 판교로','2026-12-15','업종심사',RV,'업종확인',NO,B4,memo='환불 기준 확인 필요',by='담당자A · 12-27 15:02'),
 S('C',3,'이*영','서울 은평구 은평로','2026-12-16','업종심사',AP,'',NO,B4),
 S('K',10,'임*아','강원 춘천시 춘천로','2026-12-14','업종심사',AP,'',NO,B4,sale='86,000원'),
 S('L',11,'서*라','서울 성동구 성수이로','2026-12-26','업종심사',AU,'AI업종조사',NO,B4),
 S('J',9,'강*수','부산 해운대구 센텀로','2026-12-20','보증보험',WT,'동의대기',NO,B4,'가입필요','5,000만 원','',memo='조건 협의 완료',by='담당자A · 12-28 10:05'),
 S('G',7,'오*정','대전 유성구 대학로','2025-08-29','심사완료',RV,'증액필요',NO,'보증보험가입필요','가입필요','1,000만 원','2027-08-30','14,200,000원','2,000만 원으로 협의','담당자C · 12-28 09:40'),
 S('H',8,'윤*호','인천 남동구 인하로','2026-10-17','심사완료',RV,'신규필요',NO,'보증보험가입필요','가입필요','','','7,200,000원','금액 안내함','담당자C · 12-27 17:09'),
 S('B',2,'김*수','서울 서초구 서초대로','2026-01-19','심사완료',RV,'갱신확인',OK,'','만료예정','1,000만 원','2027-01-20','5,310,000원','1월 초 연락 예정','담당자C · 12-26 13:30'),
 S('P',14,'조*현','전북 전주시 효자로','2025-12-19','심사완료',RV,'갱신확인',NO,'보증보험기간만료','기간만료','1,000만 원','2026-12-20','1,310,000원','갱신 의사 확인 중','담당자C · 12-24 10:00'),
 S('D',4,'박*민','인천 연수구 송도대로','2025-11-28','심사완료','','',OK,'','가입완료','3,000만 원','2027-11-30','8,430,000원','간편결제 추가 요청 처리','담당자A · 12-19 16:31'),
 S('Q',15,'한*솔','경남 창원시 원이대로','2025-12-07','심사완료','','',OK,sale='840,000원',memo='보증보험 없이 운영하기로 함',by='담당자C · 12-10 14:20'),
 S('R',16,'남*진','서울 관악구 관악로','2026-12-20','심사완료','','',NO,'심사거절',memo='취급 제한 업종',by='담당자A · 12-22 11:15'),
 S('T',18,'신*우','울산 남구 삼산로','2026-05-01','심사완료','','',NO,'기타: 판매자 요청','가입완료','500만 원','2027-05-02','1,120,000원','1월 중 재개 여부 확인','담당자A · 12-23 16:20')]}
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
COLS = [('판매자','sm'),('사업자정보','md'),('연락처 / 주소','md'),('가입일','xs'),('진행단계','xs'),('처리상태','sm'),('정산여부','sm'),('보증보험상태','md'),('30일 매출','sm'),('최근메모','')]
def grid(keys, m=None, sel=None):
    m = m or {}; h = '<table><colgroup>' + ('<col style="width:40px">' if sel is not None else '') + ''.join(f'<col style="{f"width:var(--col-{w})" if w else ""}">' for _, w in COLS) + '</colgroup><thead><tr>'
    if sel is not None: h += '<th><span class="ck"></span></th>'
    h += ''.join(f'<th{" class=num" if n=="30일 매출" else ""}>{n}</th>' for n, _ in COLS) + '</tr></thead><tbody>'
    def td(k, f, inner, cls=''):
        n = m.get(f + ':' + k); return M(n, inner, 'td', cls) if n else f'<td class="{cls}">{inner}</td>'
    for k in keys:
        r = D[k]
        h += '<tr>' + ('' if sel is None else f'<td><span class="ck {"y" if k in sel else "" if r["st"]==AP else "d"}">{"✓" if k in sel else ""}</span></td>')
        h += td(k,'name',f'<span class="lk">{r["n"]}</span><span class="sub">{r["id"]}</span>') + td(k,'biz',cell(f'{r["n"]} 상호 · {r["rep"]}', r['no'])) + td(k,'tel',cell(r['tel'], r['addr'])) + td(k,'join',r['joined'][2:]) + td(k,'stage',r['stage'])
        h += td(k,'st',(c(r['st'], ST[r['st']]) if r['st'] else '-') + (f'<span class="sub">{r["why"]}</span>' if r['why'] else ''))
        h += td(k,'ok',c(r['ok'], 'k' if r['ok']==OK else 'x') + (f'<span class="sub" title="{r["okwhy"]}">{r["okwhy"]}</span>' if r['okwhy'] else ''))
        h += td(k,'ins',(c(r['ins'], INS[r['ins']]) if r['ins'] else '-') + (f'<span class="sub">{" · ".join(x for x in (r["amt"], r["exp"][2:]) if x)}</span>' if r['amt'] else ''))
        h += td(k,'sale',r['sale'] or '-','num') + td(k,'memo',cell(r['memo'], r['by'])) + '</tr>'
    return h + '</tbody></table>'
TABS = [('전체',''),('서명대기',14),('서류확인',9),('업종심사',14),('보증보험',12),('심사완료','')]
TOT = {'전체':'1,288','서명대기':'31','서류확인':'26','업종심사':'20','보증보험':'27','심사완료':'1,204'}
def pills(on, *a): return ''.join(f'<span class="pill{" on" if x==on else ""}">{x}</span>' for x in ('전체',)+a)
def shell(main, over=''): return f'''<div class="fit"><div class="app"><div class="top"><b>페이앱 운영센터</b><span class="btn">페이앱 ▾</span><span class="sp"></span><span>담당자A</span><span class="btn">로그아웃</span></div><div class="wrap"><div class="lnb"><div class="on">판매자통합관리</div><div>입금취소관리</div><div>문의</div><div>현황</div><div>설정</div></div><div class="main">{main}</div></div>{over}</div></div>'''
def lst(tab, keys, m=None, sel=None, note=False, over='', pop=''):
    """목록 화면. m: {부위 이름: 번호}"""
    m = m or {}; q = lambda k, h, cls='', st='': M(m[k], h, 'div', cls, st) if k in m else f'<div class="{cls}" style="{st}">{h}</div>'
    tabs = ''.join(f'<span class="t{" on" if t==tab else ""}">{t}{f"<span class=cnt>{n}</span>" if n else ""}</span>' for t, n in TABS)
    f1 = q('date', '<span class="l">가입일</span><span class="inp ph" style="width:116px">시작일</span>~<span class="inp ph" style="width:116px">종료일</span>' + ''.join(f'<span class="btn">{x}</span>' for x in ['당일','3일','일주일','1개월','2개월','3개월','6개월']), 'g')
    f2 = q('st', '<span class="l">처리상태</span>' + pills('전체', RV, AP, WT, AU), 'g')
    f3 = q('ok', '<span class="l a">정산여부</span>' + pills('전체', OK, NO), 'g')
    f4 = q('ins', '<span class="l">보증보험상태</span>' + pills('전체', *INS), 'g')
    f5 = q('q', '<span class="l">검색어</span><span class="inp ph" style="width:360px">판매자명, 아이디, 전화번호, 등록번호</span><span class="btn p">검색</span><span class="btn">초기화</span>', 'g')
    n = q('note', '<b>판매자미확인 3건</b><span>어느 판매자의 계약서인지 확인이 필요합니다.</span><span class="sp"></span><span class="btn">판매자 지정</span>', 'note') if note else ''
    if sel is None: left = f'<span>총 <b>{TOT[tab] if keys else 0}</b>명</span>'
    else: left = q('sel', f'<span>선택 <b style="color:var(--link-deep)">{len(sel)}</b> / 총 <b>{TOT[tab]}</b>명</span><span class="btn p">선택승인</span>', 'g')
    bar = f'<div class="bar">{left}<span class="sp"></span>{q("size", "50개 보기 ▾", "btn")}<div style="position:relative">{q("col", "컬럼 설정", "btn")}{pop}</div></div>'
    return shell(f'<div class="tabs">{q("tabs", tabs, "g", "gap:32px")}<span class="sp"></span>{q("add", "계약서 수동등록", "btn b")}</div><div class="find"><div class="r">{f1}</div><div class="r">{f2}{f3}</div><div class="r">{f4}</div><div class="r">{f5}</div></div>{n}{bar}<div class="scr">{grid(keys, m, sel) if keys else "<div class=none>" + M(m["none"], "데이터가 없습니다.", "span") + "</div>"}</div>{q("page", "<span>‹</span><span class=on>1</span>" + ("<span>2</span><span>3</span>" if keys else "") + "<span>›</span>", "pg")}', over)
def pop(title, body, foot, w=560, cls=''): return f'<div class="dim"><div class="pop {cls}" style="width:{w}px"><div class="hd">{title}<span class="sp"></span><span class="cl">✕</span></div><div class="bd">{body}</div><div class="ft">{foot}</div></div></div>'
def alert(t, n1=1, n2=2, btn='확인'): return f'<div class="dim"><div class="pop al">{M(n1, t, "div", "tx")}<div class="ft">{b("취소","w")}{b(btn,"p w",n2)}</div></div></div>'
def tb(heads, rows, tight=True, on=None):
    h = f'<table class="{"tight" if tight else ""}"><colgroup>' + ''.join(f'<col style="{f"width:{w}px" if w else ""}">' for _, w in heads) + '</colgroup><thead><tr>' + ''.join(f'<th>{t}</th>' for t, _ in heads) + '</tr></thead><tbody>'
    return h + (''.join(f'<tr class="{"on" if i==on else ""}">' + ''.join(f'<td>{x or "-"}</td>' for x in r) + '</tr>' for i, r in enumerate(rows)) or f'<tr><td colspan="{len(heads)}" style="height:80px;text-align:center;color:var(--body)">데이터가 없습니다.</td></tr>') + '</tbody></table>'
def kv(*p, one=False): return f'<div class="kv{" o1" if one else ""}">' + ''.join(f'<div>{k}</div><div>{v or "-"}</div>' for k, v in p) + '</div>'
def opt(items, sel, kind='rd'): return '<div class="opt">' + ''.join(f'<div><span class="{kind}{" y" if i in sel else ""}">{"✓" if kind=="ck" and i in sel else ""}</span>{t}</div>' for i, t in enumerate(items)) + '</div>'
# ───────── 판매자 상세 (탭 구성은 모든 단계에서 같고 값만 달라진다)
DT = ['기본정보','계약·서류','업종심사','보증보험','결제·정산','메모·이력']
def sec(title, btns, body, n=None, nb=None):
    bt = f'<span class="g">{btns}</span>' if btns else ''
    if nb: bt = M(nb, btns, 'span', 'g')
    inner = f'<div class="sh"><b>{title}</b><span class="sp"></span>{bt}</div>{body}'
    return M(n, inner) if n else f'<div>{inner}</div>'
def det(k, tab, body, over='', m=None):
    r = D[k]; m = m or {}; q = lambda x, h, cls: M(m[x], h, 'div', cls) if x in m else f'<div class="{cls}">{h}</div>'
    s = f'<span><i>진행단계</i>{r["stage"]}</span><span><i>처리상태</i>{c(r["st"], ST[r["st"]])+" "+r["why"] if r["st"] else "-"}</span><span><i>정산여부</i>{c(r["ok"], "k" if r["ok"]==OK else "x")} {r["okwhy"]}</span>'
    modal = f'<div class="dim"><div class="pop det"><div class="hd">{r["n"]}<span class="sub" style="font-weight:400">{r["id"]}</span>{q("sum", s, "sum")}<span class="sp"></span>{q("nav", "<span class=btn>‹ 이전</span><span class=btn>다음 ›</span>", "g")}<span class="cl">✕</span></div><div class="dt">{"".join(f"<span class=\'t{chr(32)+chr(111)+chr(110) if t==tab else chr(32)}\'>{t}</span>" for t in DT)}</div><div class="bd">{body}</div></div></div>'
    return lst(r['stage'], KEYS[r['stage']], sel=[] if r['stage']=='업종심사' else None, over=modal + over)
KEYS = {'서명대기': fill('WUVX','서명대기',WT,'서명대기'), '서류확인': fill('EANM','서류확인',AU,'AI서류검사'), '업종심사': fill('KFCL','업종심사',AU,'AI업종조사'),
 '보증보험': fill('HGJBP','심사완료',RV,'갱신확인',ok=OK,okwhy='',ym='2026-01',ins='만료예정',amt='1,000만 원',exp='2027-01-25',sale='3,240,000원'), '심사완료': fill('BDQGPRT','심사완료','','',ok=OK,okwhy='',ym='2026-03',sale='1,870,000원')}
P = {}
def A(n, t, *l, **k): return dict(n=n, title=t, lines=list(l), **k)
def go(t, sheet, state=None, label='화면 보기'): return dict(t=t + ' ', go=dict(sheet=sheet, label=label, **({'state': state} if state else {})))
def SCR(id, label, html, *an, fit=W): 
    P[id] = html; return dict(id=id, label=label, html=f'pages/{id}.html', css='ui/pages.css', fit=fit, annotations=list(an))
Q = lambda k, v: dict(k=k, v=v)
def sheet(id, tab, title, path, icon, pc=None, mobile=None, **bl):
    dv = {}
    if pc: dv['pc'] = dict(states=pc)
    if mobile: dv['mobile'] = dict(states=mobile)
    return dict(id=id, tab=tab, title=title, menuPath=path, icon=icon, devices=dv, blocks=bl)
# ═════════ 1. 판매자통합관리 > 목록
colpop = '<div class="cs">' + '<div class="hh">컬럼 설정</div>' + M(2, ''.join(f'<div><span class="ck {"y" if i<10 else ""}">{"✓" if i<10 else ""}</span>{t}<span class="h">⠿</span></div>' for i, t in enumerate([x for x, _ in COLS] + ['이메일','정산 계좌','정산 주기','수수료','최근 접속일'])), 'div', 'li') + M(3, '<span class="btn">기본값으로</span><span class="btn p">적용</span>', 'div', 'ff') + '</div>'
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
  A(10,'판매자',go('누르면 판매자상세를 엽니다.','sd-info')),
  A(11,'처리상태','아랫줄 사유는 시스템이 자동으로 표시합니다. 처리할 일이 없으면 하이픈(-)으로 표시합니다.'),
  A(12,'정산여부','정산불가는 아랫줄에 사유를 표시합니다. 심사가 끝나지 않으면 심사미완료입니다.'),
  A(13,'보증보험상태','아랫줄에 보증금액과 만료일을 표시합니다.','보증보험이 필요 없는 판매자는 하이픈(-)으로 표시합니다.'),
  A(14,'최근메모',go('마지막 메모 1건을 표시합니다. 누르면 메모·이력을 엽니다.','sd-memo')),
  A(15,'버튼 - 계약서 수동등록',go('자동으로 접수되지 않은 계약서를 등록합니다.','sl-register')),
  A(16,'페이지 이동','하단에 고정합니다. 목록은 컬럼명을 고정한 채 안에서 스크롤합니다.')),
 SCR('sign','서명대기', lst('서명대기', KEYS['서명대기'], {'st:U':1,'st:V':2,'st:W':3}),
  A(1,'발송실패',go('계약서가 나가지 않은 판매자입니다. 이메일을 고쳐 다시 보냅니다.','sd-doc','resend')),
  A(2,'장기미회신','정해진 횟수만큼 재안내해도 서명하지 않은 판매자입니다. 자동 재안내를 멈춥니다.'),
  A(3,'서명대기','판매자 서명을 기다립니다. 서명과 서류 제출이 끝나면 서류확인으로 자동 이동합니다.')),
 SCR('doc','서류확인', lst('서류확인', KEYS['서류확인'], {'note':1,'st:A':2,'st:N':3,'st:M':4}, note=True),
  A(1,'판매자미확인',go('판매자가 정해지지 않아 목록에는 표시하지 않습니다.','sl-assign')),
  A(2,'판독불가, 정보불일치',go('AI가 판단하지 못한 서류입니다. 담당자가 원본을 보고 확인합니다.','sd-doc')),
  A(3,'파일재요청','잘못된 파일을 판매자에게 다시 요청한 상태입니다.'),
  A(4,'AI서류검사','통과하면 업종심사로 자동 이동합니다.')),
 SCR('biz','업종심사', lst('업종심사', KEYS['업종심사'], {'sel':1,'st:C':2,'st:F':3,'st:L':4}, sel=['C','K']),
  A(1,'선택승인',go('승인대기 판매자만 체크할 수 있습니다. 선택한 판매자가 없으면 버튼이 비활성됩니다.','sl-list','bulk')),
  A(2,'승인대기','AI 업종 조사에서 보증보험이 필요 없다고 판단해 담당자 승인만 남은 판매자입니다.'),
  A(3,'업종확인',go('보증보험이나 거절 여부를 담당자가 판단해야 합니다.','sd-biz')),
  A(4,'AI업종조사','조사가 끝나면 승인대기 또는 검토필요로 바뀝니다.')),
 SCR('ins','보증보험', lst('보증보험', KEYS['보증보험'], {'ins:G':1,'st:J':2,'ins:B':3,'ins:P':4}),
  A(1,'가입필요','보증보험이 없거나 보증금액이 부족한 판매자입니다. 처리상태에 신규필요 / 증액필요로 구분합니다.'),
  A(2,'동의대기','판매자의 SGI 개인정보 동의를 기다립니다.'),
  A(3,'만료예정','정산가능을 유지합니다. 갱신을 안내하고 보증보험을 요청합니다.'),
  A(4,'기간만료',go('담당자가 갱신 또는 미갱신을 정해야 하는 판매자입니다. 처리하면 이 탭에서 사라집니다.','sd-ins','expired'))),
 SCR('done','심사완료', lst('심사완료', KEYS['심사완료'], {'ok:D':1,'ok:R':2,'ok:T':3}),
  A(1,'정산가능','정산이 나가는 판매자입니다.'),
  A(2,'정산불가','사유를 아랫줄에 표시합니다.'),
  A(3,'기타 사유','직접 입력한 내용을 표시합니다. 길면 말줄임하고 마우스를 올리면 전체를 표시합니다.')),
 SCR('col','컬럼 설정', lst('전체', list('VAFJGBPDRQTUEH'), {'col':1}, note=True, pop=colpop),
  A(1,'버튼 - 컬럼 설정','누르면 버튼 아래에 열립니다. 바깥을 누르면 저장하지 않고 닫습니다.'),
  A(2,'컬럼 목록','체크한 컬럼만 표시하고, 오른쪽 손잡이를 끌어 순서를 바꿉니다. 판매자 컬럼은 해제할 수 없습니다.'),
  A(3,'버튼 - 적용','모든 탭에 똑같이 적용합니다. 기본값으로: 처음 구성으로 되돌립니다.')),
 SCR('bulk','선택승인 알림', lst('업종심사', KEYS['업종심사'], sel=['C','K'], over=alert('선택한 2명을 승인하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='선택한 2명을 승인하시겠습니까?')),A(2,'버튼 - 확인','심사완료, 정산가능으로 바뀝니다. 실패한 판매자는 목록에 남기고 건수를 알립니다.')),
 SCR('empty','데이터 없음', lst('서류확인', [], {'none':1}),
  A(1,'문구',dict(t='안내 문구 ',copy='데이터가 없습니다.'),'모든 탭에서 공통으로 사용합니다.'))],
 policyHtml='notes/policy-list.html', flow=[[dict(label='서명대기: 계약서 발송 후 서명과 서류를 받음',sheet='sl-list',state='sign',n=3),dict(label='서류확인: AI가 판단하지 못한 서류 확인',sheet='sl-list',state='doc',n=2),dict(label='업종심사: 승인대기 선택승인',sheet='sl-list',state='biz',n=1),dict(label='보증보험: 필요한 판매자만 진행',sheet='sl-list',state='ins',n=1),dict(label='심사완료: 정산가능 또는 정산불가',sheet='sl-list',state='done',n=1)]],
 questions=[Q('만료예정 기준','만료 **1개월 전**과 **2개월 전** 중 어느 시점부터 표시할지 정해야 합니다.'),Q('보증보험 기준 초과','결제 금액이나 월 매출이 기준을 넘은 판매자를 **자동으로 정산불가**로 바꿀지, **담당자가 확인한 뒤** 바꿀지 정해야 합니다.'),Q('개인정보 표시','전화번호·주소를 **전체 표시**할지 **일부 가림**으로 할지 정해야 합니다.')])
# ═════════ 계약서 수동등록 / 판매자 지정 (서로 다른 팝업)
CAND = [('판매자V','판매자V 상호 · 윤*아','123-45-***19','010-****-0019','서명대기'),('판매자W','판매자W 상호 · 문*호','123-45-***21','010-****-0021','서명대기'),('판매자X','판매자X 상호 · 안*정','123-45-***22','010-****-0022','서명대기'),('판매자A','판매자A 상호 · 홍*동','123-45-***01','010-****-0001','서류확인'),('판매자E','판매자E 상호 · 최*진','123-45-***05','010-****-0005','서류확인'),('판매자D','판매자D 상호 · 박*민','123-45-***04','010-****-0004','심사완료'),('판매자Q','판매자Q 상호 · 한*솔','123-45-***15','010-****-0015','심사완료')]
def search(q, total, on, n=None, ns=None, h=212):
    s = f'<div class="g" style="width:100%"><span class="inp {"f" if q else "ph"}" style="flex:1">{q or "판매자명, 아이디, 전화번호, 등록번호"}</span><span class="btn p">검색</span></div>'
    t = f'<div class="sub" style="margin:10px 0 6px">검색 결과 {total}명</div><div class="scr" style="margin:0;height:{h}px;flex:none">' + tb([('',44),('판매자',100),('사업자정보',190),('등록번호',130),('전화번호',130),('진행단계',0)], [(f'<span class="rd{" y" if i==on else ""}"></span>',)+x for i, x in enumerate(CAND)], on=on) + '</div>'
    return (M(n, s) if n else s) + (M(ns, t) if ns else t)
radio = lambda opts, on: '<div class="g" style="gap:20px">' + ''.join(f'<span class="g"><span class="rd{" y" if x==on else ""}"></span>{x}</span>' for x in opts) + '</div>'
reg = pop('계약서 수동등록', f'<div><div class="lb">판매자</div>{search("0100", "328", 0, 1, 2)}</div><div class="two">{M(3, "<div class=lb>접수 경로</div>"+radio(["유캔싸인","메일","우편"],"우편"))}{M(4, "<div class=lb>서류 구분</div>"+radio(["계약서 전체","추가 서류"],"계약서 전체"))}</div>' + M(5, '<div class="lb">파일</div><div class="opt"><div><span class="btn">파일 선택</span><span class="sub">PDF, JPG, PNG</span></div><div>계약서_스캔.pdf <span class="sub">4.2MB</span><span class="sp"></span>✕</div><div>통장사본.jpg <span class="sub">1.1MB</span><span class="sp"></span>✕</div></div>'), b('취소') + b('등록','p',6), 760)
sh_reg = sheet('sl-register','계약서 수동등록','계약서 수동등록','판매자통합관리 > 계약서 수동등록','doc-check',[SCR('reg','등록', lst('서명대기', KEYS['서명대기'], over=reg),
  A(1,'판매자 검색','2자 이상 입력하고 [검색]을 누릅니다. 전화번호는 4자리 이상 입력해야 합니다.'),
  A(2,'검색 결과','목록 안에서 스크롤하며 20명씩 이어서 불러옵니다. 1명을 선택합니다.','결과가 없으면 “데이터가 없습니다.”를 표시합니다.'),
  A(3,'접수 경로','유캔싸인 / 메일 / 우편 중 하나를 선택합니다.'),
  A(4,'서류 구분','계약서 전체: 계약서와 첨부 서류를 새로 등록합니다.','추가 서류: 접수한 계약서에 파일만 추가합니다.'),
  A(5,'파일','여러 개를 한 번에 올릴 수 있습니다.'),
  A(6,'버튼 - 등록','서류확인의 자동처리중(AI서류검사)으로 이동하고 유캔싸인 재안내를 중단합니다.','접수한 계약서가 이미 있으면 바꿀지 확인합니다. 이전 계약서는 이력에 남습니다.'))],
 policyHtml='notes/policy-register.html', questions=[Q('파일 제한','파일당 최대 용량과 개수를 개발 확인 후 정해야 합니다.')])
asg = pop('판매자 지정', '<div style="display:grid;grid-template-columns:300px 1fr;gap:24px"><div>' + M(1, '<div class="lb">판매자미확인 계약서 3건</div><div class="scr" style="margin:0;height:420px">' + tb([('접수 경로',90),('접수일시',0)], [('메일','12-28 08:51'),('유캔싸인','12-27 19:12'),('메일','12-27 14:30')], on=0) + '</div>') + '</div><div style="display:grid;gap:16px;align-content:start">' + M(2, '<div class="sh"><span class="lb" style="margin:0">계약서에서 읽은 정보</span><span class="sp"></span><span class="btn">원본 보기</span></div>' + kv(('상호','판매자V 상호'),('대표자','윤*아'),('등록번호','123-45-***19'),('전화번호','010-****-0033'))) + f'<div><div class="lb">판매자</div>{search("판매자V", "7", 0, 3, 4)}</div></div></div>', b('가입하지 않은 판매자','',5) + '<span class="sp"></span>' + b('취소') + b('지정','p',6), 1080)
sh_asg = sheet('sl-assign','판매자 지정','판매자 지정','판매자통합관리 > 판매자미확인 > 판매자 지정','user-plus',[SCR('assign','지정', lst('서류확인', KEYS['서류확인'], note=True, over=asg),
  A(1,'판매자미확인 계약서','유캔싸인·메일로 들어왔지만 판매자를 자동으로 찾지 못한 계약서입니다.'),
  A(2,'계약서에서 읽은 정보','AI가 읽은 값입니다. 원본 보기를 누르면 계약서를 새 창으로 엽니다.'),
  A(3,'판매자 검색','AI가 읽은 상호로 먼저 검색해 둡니다. 다른 검색어로 다시 찾을 수 있습니다.'),
  A(4,'검색 결과','목록 안에서 스크롤하며 1명을 선택합니다.'),
  A(5,'버튼 - 가입하지 않은 판매자','가입 안내를 보냅니다. 가입하면 계약서를 자동으로 지정합니다.'),
  A(6,'버튼 - 지정','선택한 판매자의 서류확인으로 이동하고 AI 서류 검사를 시작합니다.'))],
 policyHtml='notes/policy-assign.html', questions=[Q('가입하지 않은 판매자','계약서만 온 경우 **가입 안내 후 보관**하는 방식이 맞는지, 보관 기간은 얼마로 할지 정해야 합니다.')])
# ═════════ 2. 판매자상세
info = lambda k: sec('판매자 정보','',kv(('판매자명',D[k]['n']),('아이디',D[k]['id']),('구분','개인사업자'),('등급','일반판매자'),('전화번호',D[k]['tel']),('이메일',D[k]['em']),('주소',D[k]['addr']+' ***'),('가입일',D[k]['joined']),('최근 접속일','2026-12-28 09:14'),('사용 목적','의류 판매')),1) + sec('사업자 정보','',kv(('상호',D[k]['n']+' 상호'),('대표자',D[k]['rep']),('등록번호',D[k]['no']),('대표자 연락처',D[k]['tel']),('홈페이지','https://sample-shop.example'),('판매 상품','의류')),2)
d_info = sheet('sd-info','기본정보','기본정보','판매자통합관리 > 판매자 > 기본정보','user-plus',[SCR('d-info','기본', det('A','기본정보',info('A'),m={'sum':3,'nav':4}),
  A(1,'판매자 정보','가입할 때 입력한 정보입니다.'),A(2,'사업자 정보','개인은 등록번호를 하이픈(-)으로 표시합니다.'),
  A(3,'현재 상태','진행단계, 처리상태, 정산여부를 모든 탭에서 고정 표시합니다.'),A(4,'이전 / 다음','목록의 검색 결과 순서대로 이동합니다.'))], policyHtml='notes/policy-detail.html')
HS = [('회차',52),('발송일시',108),('방법',104),('받는 곳',0),('보낸 사람',76),('결과',70)]; HF = [('서류',130),('차수',56),('접수 경로',100),('접수일시',120),('검사결과',0)]
def docs(send, files, on, paper, cmp, m=None, off=()):
    m = m or {}; bt = lambda t, k='': b(t, 'off' if t in off else k)
    left = sec('계약서 발송이력', bt('계약서 재발송'), f'<div class="scr" style="margin:0;height:156px">{tb(HS, send)}</div>', m.get('send')) + '<div style="height:20px"></div>' + sec('제출서류', bt('계약서 수동등록') + bt('판매자 변경'), f'<div class="scr" style="margin:0;height:280px">{tb(HF, files, on=on)}</div>', m.get('file'))
    right = sec('원본', '<span class="btn">확대</span><span class="btn">회전</span><span class="btn">내려받기</span>', f'<div class="paper">{paper}</div>', m.get('paper')) + '<div style="height:20px"></div>' + sec('대조결과', bt('파일재요청') + bt('검토완료','p'), f'<div class="box">{tb([("항목",90),("가입 정보",0),("서류에서 읽은 값",0),("결과",96)], cmp)}</div>', m.get('cmp'))
    return f'<div class="two"><div>{left}</div><div>{right}</div></div>'
SA = [('1회','12-18 14:02','이메일','s01****@sample.com','시스템','서명완료')]; G = c('일치','k')
FA = [('계약서','1차','유캔싸인','12-23 10:20',G),('사업자등록증','1차','유캔싸인','12-23 10:20',G),('신분증','1차','유캔싸인','12-23 10:20',G),('통장 사본','1차','유캔싸인','12-23 10:20',c('판독불가','o'))]
PA = '<div><b>통장 사본</b><br>은행 샘플은행<br>계좌번호 123-****-01<br><span class="hl">예금주 판*자A</span></div>'
CA = [('은행','샘플은행','샘플은행',G),('계좌번호','123-****-01','123-****-01',G),('예금주','판매자A','<span class="inp ph" style="width:150px;height:28px">직접 입력</span>',c('판독불가','o'))]
docA = lambda m=None: docs(SA, FA, 3, PA, CA, m)
FN = FA[:3] + [('통장 사본','1차','유캔싸인','12-23 10:20',c('판독불가','o')),('통장 사본','2차','판매자 제출','12-28 11:32',c('정보불일치','o'))]
docN = docs(SA, FN, 4, '<div><b>통장 사본</b><br>은행 샘플은행<br>계좌번호 123-****-13<br><span class="hl">예금주 배*린</span></div>', [('은행','샘플은행','샘플은행',G),('계좌번호','123-****-13','123-****-13',G),('예금주','판매자N','배*린',c('정보불일치','o'))], {'file':1,'cmp':2})
docV = docs([('3회','12-28 09:20','이메일','s19****@sample.com','담당자B','발송완료'),('2회','12-24 10:00','알림톡, 이메일','010-****-0019','시스템','미서명'),('1회','12-18 14:02','이메일','s19****@sample.com','시스템','미서명')], [], None, '<span style="color:var(--body)">데이터가 없습니다.</span>', [], {'file':1}, off=('판매자 변경','파일재요청','검토완료'))
rq = '<div class="opt">' + ''.join(f'<div><span class="ck{" y" if on else ""}">{"✓" if on else ""}</span>{t}<span class="sp"></span>{f"<span class=btn style=min-width:180px;justify-content:space-between>{w}<span>▾</span></span>" if on else ""}</div>' for t, on, w in [('사업자등록증',0,''),('신분증',1,'뒷자리 가림 필요'),('통장 사본',1,'예금주 확인 불가'),('추가 서류',0,'')]) + '</div>'
P_req = pop('파일재요청', M(1, '<div class="lb">다시 받을 파일</div>'+rq) + M(2, '<div class="lb">보내는 방법</div><div class="g" style="gap:20px"><span class="g"><span class="ck y">✓</span>알림톡 010-****-0001</span><span class="g"><span class="ck y">✓</span>이메일 s01****@sample.com</span></div>'), b('취소') + b('요청','p',3))
P_snd = pop('계약서 재발송', M(1, '<div class="lb">이메일</div><span class="inp f" style="width:100%">s19****@sample.com</span>') + M(2, '<div class="g"><span class="ck y">✓</span>알림톡 함께 보내기 010-****-0019</div>'), b('취소') + b('재발송','p',3), 480)
P_chg = pop('판매자 변경', kv(('현재 판매자','판매자A (sample01)'),one=True) + f'<div><div class="lb">변경할 판매자</div>{search("", "0", None, 1)}</div>'.replace(tb([('',44),('판매자',100),('사업자정보',190),('등록번호',130),('전화번호',130),('진행단계',0)], [('<span class="rd"></span>',)+x for x in CAND]), '<div class="none">판매자를 검색해 주세요.</div>') + M(2, '<div class="g"><span class="ck"></span>판매자미확인으로 옮기기</div>'), b('취소') + b('변경','p',3), 760)
d_doc = sheet('sd-doc','계약·서류','계약·서류','판매자통합관리 > 판매자 > 계약·서류','doc-check',[
 SCR('d-doc','기본', det('A','계약·서류',docA({'send':1,'file':2,'paper':3,'cmp':4})),
  A(1,'계약서 발송이력',go('자동·수동 발송을 모두 표시합니다. 버튼 - 계약서 재발송:','sd-doc','resend')),
  A(2,'제출서류','누르면 오른쪽에 원본과 대조결과를 표시합니다. 다시 받은 파일은 차수를 올려 추가하고 이전 파일은 남깁니다.',go('버튼 - 계약서 수동등록:','sl-register'),go('버튼 - 판매자 변경: 다른 판매자의 계약서일 때 사용합니다.','sd-doc','change')),
  A(3,'원본','AI가 읽지 못한 위치를 강조합니다.'),
  A(4,'대조결과','판독불가 항목은 담당자가 직접 입력합니다.',go('버튼 - 파일재요청: 잘못된 파일만 다시 받습니다.','sd-doc','request'),'버튼 - 검토완료: 확인할 항목이 없으면 활성화되고, 누르면 업종심사로 이동합니다.')),
 SCR('again','재접수', det('N2','계약·서류',docN),
  A(1,'제출서류','판매자가 다시 낸 파일을 2차로 추가합니다. AI가 먼저 검사하고, 통과하면 업종심사로 자동 이동합니다.'),
  A(2,'대조결과','통과하지 못하면 검토필요로 표시합니다. 담당자가 [검토완료] 또는 [파일재요청]을 누릅니다.')),
 SCR('d-docnone','데이터 없음', det('V','계약·서류',docV),
  A(1,'제출서류','접수한 서류가 없으면 “데이터가 없습니다.”를 표시하고 쓸 수 없는 버튼은 비활성됩니다.')),
 SCR('request','파일재요청', det('A','계약·서류',docA(),P_req),
  A(1,'다시 받을 파일','1개 이상 선택하고 사유를 고릅니다. AI가 찾은 사유를 기본으로 채우며, 목록에 없으면 직접 입력합니다.'),
  A(2,'보내는 방법',go('알림톡과 이메일로 파일 제출 링크를 보냅니다.','sf-send')),
  A(3,'버튼 - 요청','회신대기(파일재요청)로 바뀝니다. 답이 없으면 자동으로 재안내합니다.')),
 SCR('resend','계약서 재발송', det('V','계약·서류',docV.replace('mark in','').replace('<span class="n">1</span>',''),P_snd),
  A(1,'이메일','수정하면 판매자 정보에도 반영합니다.'),A(2,'알림톡 함께 보내기','선택하면 알림톡도 보냅니다.'),
  A(3,'버튼 - 재발송','회신대기(서명대기)로 바뀝니다. 서류확인 이후에 보내면 서명대기로 돌아갑니다.')),
 SCR('change','판매자 변경', det('A','계약·서류',docA(),P_chg),
  A(1,'판매자 검색','계약서 수동등록의 판매자 검색과 같습니다.'),A(2,'판매자미확인으로 옮기기','맞는 판매자를 찾을 수 없을 때 선택합니다.'),
  A(3,'버튼 - 변경','계약서와 첨부 파일을 옮기고 기존 판매자는 서명대기로 돌아갑니다. 양쪽 이력에 기록합니다.'))],
 policyHtml='notes/policy-doc.html', flow=[[dict(label='서류별 원본과 대조결과 확인',sheet='sd-doc',state='d-doc',n=4),dict(label='잘못된 파일을 선택해 파일재요청',sheet='sd-doc',state='request',n=3),dict(label='판매자가 다시 제출한 파일 확인',sheet='sd-doc',state='again',n=2)]],
 questions=[Q('재안내 주기','서명 재안내와 파일재요청 재안내를 **며칠 간격, 최대 몇 회**로 할지 정해야 합니다.')])
def bizb(a, m=None, off=()):
    m = m or {}; bt = lambda t, k='': b(t, 'off' if t in off else k); v = lambda x: x if a else ''
    return sec('AI 업종조사','',kv(('판매 상품',v('온라인 콘텐츠 정기결제')),('판매 채널',v('홈페이지, 인스타그램')),('운영 기간',v('약 1년 6개월')),('사업자 정보',v('가입 정보와 일치')),('조사 의견',v('무형 상품, 환불 기준 없음')),('조사일시',v('2026-12-27 14:10'))),m.get('ai')) + sec('조사근거','',f'<div class="box">{tb([("구분",140),("내용",0),("확인일시",140),("",90)], [("홈페이지","https://sample-shop.example","12-27 14:08","<span class=btn>열기</span>"),("인스타그램","최근 게시물 2026-12-24","12-27 14:09","<span class=btn>열기</span>")] if a else [])}</div>',m.get('src')) + sec('심사결과', bt('재심사','off') + bt('거절') + bt('보증보험 요청') + bt('승인','p'), kv(('결과',''),('사유',''),('담당자',''),('처리일시','')), m.get('res'))
RJ = ['취급 제한 업종','서류 허위·위조','판매자 포기','보증보험 가입 불가','기타']
rj = lambda items, n=(1,2): M(n[0], '<div class="lb">사유</div>' + opt(items, [len(items)-1])) + M(n[1], '<span class="inp f" style="width:100%">판매자 요청으로 정산 보류</span><div class="sub" style="text-align:right;margin-top:4px">14 / 100</div>')
d_biz = sheet('sd-biz','업종심사','업종심사','판매자통합관리 > 판매자 > 업종심사','shield',[
 SCR('d-biz','기본', det('F','업종심사',bizb(1,{'ai':1,'src':2,'res':3})),
  A(1,'AI 업종조사','가입할 때 입력한 홈페이지와 사용 목적으로 AI가 조사한 결과입니다.'),A(2,'조사근거','AI가 참고한 페이지입니다. 열기를 누르면 새 창으로 엽니다.'),
  A(3,'심사결과','버튼 - 승인: 심사완료, 정산가능으로 바뀝니다.',go('버튼 - 보증보험 요청: 보증보험으로 이동합니다.','sd-ins','insreq'),go('버튼 - 거절: 심사완료, 정산불가로 바뀝니다.','sd-biz','reject'),'버튼 - 재심사: 심사가 끝난 판매자만 활성됩니다. 업종심사로 돌아갑니다.')),
 SCR('d-biznone','데이터 없음', det('A','업종심사',bizb(0,{'ai':1},('거절','보증보험 요청','승인'))),A(1,'AI 업종조사','조사 전이면 값을 모두 하이픈(-)으로 표시하고 심사 버튼은 비활성됩니다.')),
 SCR('reject','심사 거절', det('F','업종심사',bizb(1),pop('심사 거절', rj(RJ).replace('판매자 요청으로 정산 보류','운영 중단 예정').replace('14 / 100','8 / 100'), b('취소') + b('거절','p',3), 480)),
  A(1,'사유','하나를 선택합니다. 필수입니다.'),A(2,'기타 직접 입력','기타를 선택하면 표시합니다. 1~100자 필수입니다.'),A(3,'버튼 - 거절','심사완료, 정산불가(심사거절)로 바뀝니다. 사유는 판매자에게 자동으로 보내지 않습니다.'))],
 policyHtml='notes/policy-biz.html', questions=[Q('거절 사유 목록','선택 항목은 **예시**입니다. 운영팀과 정해야 합니다.'),Q('처리 권한','승인·거절·정산 변경을 **모든 담당자**에게 열지, 담당 업무별로 나눌지 정해야 합니다.')])
def insb(cur, prog, old, m=None, on=()):
    m = m or {}; bt = lambda t, k='': b(t, k if t in on else 'off')
    return sec('보증보험', bt('미갱신 처리') + bt('동의완료 처리') + bt('동의 재안내') + bt('보증보험 요청','p'), kv(*zip(('상태','구분','보증금액','보증기간','만료일','요청 사유'), cur)), m.get('cur'), None) + sec('진행이력','',f'<div class="box">{tb([("구분",160),("내용",0),("처리자",120),("일시",150)], prog)}</div>',m.get('prog')) + sec('이전 보증보험','',f'<div class="box">{tb([("보증금액",160),("보증기간",120),("만료일",140),("종료 사유",0),("처리자",120)], old)}</div>',m.get('old'))
E0 = ('',)*6
insP = lambda m=None: insb((c('기간만료','red'),'신규','1,000만 원','1년','2026-12-20',''), [('만료','보증보험 기간이 끝났습니다.','시스템','2026-12-20 00:00'),('만료 안내','알림톡 발송','시스템','2026-11-20 10:00')], [], m, ('미갱신 처리','보증보험 요청'))
d_ins = sheet('sd-ins','보증보험','보증보험','판매자통합관리 > 판매자 > 보증보험','shield',[
 SCR('d-ins','기본', det('J','보증보험',insb((c('가입필요','o'),'신규','5,000만 원','2년','','업종심사에서 요청'), [('동의 안내','알림톡 발송 1회. 다음 재안내 2026-12-31','시스템','2026-12-28 10:05'),('요청','5,000만 원, 2년','담당자A','2026-12-28 10:05')], [], {'cur':1,'prog':2,'old':3}, ('동의완료 처리','동의 재안내'))),
  A(1,'보증보험',go('버튼 - 보증보험 요청: 신규 가입, 증액, 갱신을 요청합니다.','sd-ins','insreq'),'버튼 - 동의 재안내: 안내를 바로 다시 보냅니다.','버튼 - 동의완료 처리: 판매자가 유선으로 알린 경우 담당자가 대신 처리합니다.',go('버튼 - 미갱신 처리: 만료예정, 기간만료일 때만 활성됩니다.','sd-ins','norenew')),
  A(2,'진행이력','동의가 끝나면 SGI에 자동으로 신청하고 가입 여부를 조회합니다. 가입이 확인되면 심사완료, 정산가능으로 자동 변경합니다.'),
  A(3,'이전 보증보험','갱신했거나 미갱신 처리한 보증보험을 표시합니다.')),
 SCR('expired','기간만료', det('P','보증보험',insP({'cur':1})),
  A(1,'보증보험','담당자가 매출과 업종을 확인하고 갱신 또는 미갱신을 정합니다. 자동으로 처리하지 않습니다.','갱신: 보증보험 요청','보증보험 없이 운영: 미갱신 처리')),
 SCR('d-insnone','데이터 없음', det('A','보증보험',insb(E0, [], [], {'cur':1})),A(1,'보증보험','보증보험이 필요 없거나 심사 전이면 값을 모두 하이픈(-)으로 표시합니다.')),
 SCR('insreq','보증보험 요청', det('H','보증보험',insb((c('가입필요','o'),'신규','','','','월 매출 기준 초과'), [], [], None, ('보증보험 요청',)),pop('보증보험 요청', f'<div class="two">{M(1, "<div class=lb>보증금액</div><span class=inp style=width:100%>5,000만 원<span class=sp></span>▾</span>")}{M(2, "<div class=lb>보증기간</div><span class=inp style=width:100%>2년<span class=sp></span>▾</span>")}</div>' + '<div><div class="lb">메모</div><div class="ta ph">협의한 내용을 입력하세요.</div></div>', b('취소') + b('요청','p',3), 520)),
  A(1,'보증금액','선택하거나 직접 입력합니다. 필수입니다.'),A(2,'보증기간','선택합니다. 필수입니다.'),A(3,'버튼 - 요청','판매자에게 SGI 동의 안내를 보내고 회신대기(동의대기)로 바뀝니다.')),
 SCR('norenew','미갱신 처리 알림', det('P','보증보험',insP(),alert('보증보험 없이 운영하도록<br>미갱신 처리하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='보증보험 없이 운영하도록 미갱신 처리하시겠습니까?')),A(2,'버튼 - 확인','정산가능으로 바뀌고 보증보험 탭에서 사라집니다. 이전 보증보험에 처리자와 일시를 남깁니다.','이후 매출이 보증보험 기준을 넘으면 가입필요로 다시 표시합니다.'))],
 policyHtml='notes/policy-ins.html', questions=[Q('보증 조건','선택할 수 있는 보증금액 단위와 최대 기간을 확인해야 합니다.'),Q('동의 유효기간','동의 후 얼마까지 신청에 쓸 수 있는지, 증액·갱신 때 다시 받아야 하는지 **SGI 확인**이 필요합니다.'),Q('사업자번호 없는 개인','SGI 신청에 첨부할 서류를 보증보험 담당자에게 확인해야 합니다.')])
pay = lambda m=None: (lambda m: sec('정산', b('정산 변경','p'), kv(('정산여부',c(NO,'x')),('정산불가 사유','기타: 판매자 요청으로 정산 보류'),('정산 계좌','샘플은행 123-****-18'),('정산 주기','D+5'),('보류 정산금','340,000원'),('최근 변경','담당자A · 2026-12-23 16:20')),m.get('set')) + sec('결제','',kv(('30일 매출','1,120,000원'),('건당 최대 결제','220,000원'),('결제 사용','ON'),('수수료','4.00%')),m.get('pay')) + sec('정산 변경이력','',f'<div class="box">{tb([("변경 전",150),("변경 후",150),("사유",0),("처리자",120),("일시",150)], [(OK,NO,"기타: 판매자 요청으로 정산 보류","담당자A","2026-12-23 16:20"),(NO,OK,"보증보험 가입 확인","시스템","2026-05-02 11:00")])}</div>',m.get('his')))(m or {})
d_pay = sheet('sd-pay','결제·정산','결제·정산','판매자통합관리 > 판매자 > 결제·정산','bag',[
 SCR('d-pay','기본', det('T','결제·정산',pay({'set':1,'pay':2,'his':3})),
  A(1,'정산',go('버튼 - 정산 변경: 심사완료 판매자만 활성됩니다.','sd-pay','settle')),A(2,'결제','최근 30일 매출과 건당 최대 결제를 표시합니다.'),A(3,'정산 변경이력','시스템과 담당자가 바꾼 이력을 모두 표시합니다.')),
 SCR('settle','정산 변경', det('T','결제·정산',pay(),pop('정산 변경', M(1, '<div class="lb">정산여부</div>' + radio([OK,NO],NO)) + rj(['민원 확인','결제 이상 거래','판매자 정보 확인 필요','기타'],(2,3)), b('취소') + b('저장','p',4), 480)),
  A(1,'정산여부','정산가능을 선택하면 사유를 숨깁니다.'),A(2,'사유','하나를 선택합니다. 필수입니다.'),A(3,'기타 직접 입력','기타를 선택하면 표시합니다. 1~100자 필수입니다. 목록에도 입력한 내용을 표시합니다.'),A(4,'버튼 - 저장','바로 적용하고 변경이력에 남깁니다.'))],
 policyHtml='notes/policy-pay.html', questions=[Q('정산불가 사유 목록','선택 항목은 **예시**입니다. 운영팀과 정해야 합니다.')])
memo = f'<div class="two">{sec("메모","",M(1, "<div class=g style=width:100%><span class=btn>서류처리 ▾</span><span class=\'inp ph\' style=flex:1>내용을 입력하세요.</span><span class=\'btn p\'>등록</span></div>") + "<div style=height:8px></div>" + M(2, "<div class=box>"+tb([("분류",90),("내용",0),("작성자",80),("일시",100)], [(c("주의","red"),"사업자 통장만 접수 가능","담당자A","12-23 11:05"),("서류처리","통장 예금주 확인 중","담당자B","12-28 09:42"),("통화","계약서 작성 방법 안내함","담당자A","12-22 16:10")])+"</div>"))}{sec("자동이력","",M(3, "<div class=box>"+tb([("내용",0),("처리자",90),("일시",100)], [("검토필요(판독불가)","시스템","12-23 10:21"),("계약서 접수 (유캔싸인)","시스템","12-23 10:20"),("계약서 재안내 발송","시스템","12-22 09:00"),("계약서 발송","시스템","12-18 14:02"),("가입","판매자","12-18 14:01")])+"</div>"))}</div>'
d_memo = sheet('sd-memo','메모·이력','메모·이력','판매자통합관리 > 판매자 > 메모·이력','book',[SCR('d-memo','기본', det('A','메모·이력',memo),
  A(1,'메모 작성','분류를 고르고 등록합니다. 판매자와 통화한 내용도 여기에 남깁니다.'),A(2,'메모 목록','최신순이며 주의 메모를 맨 위에 표시합니다. 본인이 쓴 메모만 수정할 수 있습니다.'),A(3,'자동이력','단계 이동, 안내 발송, 정산 변경을 자동으로 기록합니다. 수정할 수 없습니다.'))], policyHtml='notes/policy-detail.html')
# ═════════ 3. 판매자 파일제출
mob = lambda x: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="in2">{x}</div></div></div>'
def card(t, why, f): return f'<div class="card"><div><b>{t}</b><div style="color:var(--warning-deep)">{why}</div></div>' + (f'<div class="opt"><div>{f}<span class="sp"></span>✕</div></div>' if f else '<div class="g"><span class="btn">사진 찍기</span><span class="btn">파일 선택</span></div>') + '</div>'
res = lambda ic, k, t: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="res"><span class="ic {k}">{ic}</span>{M(1, f"<h1>{t}</h1>")}{M(2, "팬톡 문의", "span", "btn w")}</div></div></div>'
files2 = '<div>· 신분증: 뒷자리 가림 필요<br>· 통장 사본: 예금주 확인 불가</div>'
talk = f'<div class="fit"><div class="talk"><div class="sub" style="margin-bottom:6px;color:var(--ink)">페이앱</div><div class="bub"><div class="bh">알림톡 도착</div>{M(1, "<b>서류 재제출 안내</b><div>판매자A님, 아래 서류를 다시 제출해 주세요.</div>"+files2, "div", "bt")}{M(2, "서류 제출하기", "div", "bb")}</div></div></div>'
mail = f'<div class="fit"><div class="mail"><div class="mb"><div class="sub">보낸 사람: 페이앱 · 받는 사람: s01****@sample.com</div>{M(1, "<h1 style=font-size:20px;line-height:28px>[페이앱] 서류 재제출 안내</h1><div style=margin-top:12px>판매자A님, 아래 서류를 다시 제출해 주세요.</div><div style=margin-top:12px>"+files2+"</div>")}{M(2, "서류 제출하기", "div", "big")}</div></div></div>'
f_send = sheet('sf-send','안내 발송','파일 제출 안내','판매자상세 > 계약·서류 > 파일재요청 > 판매자에게 발송','bell',[SCR('mail','이메일', mail,A(1,'본문','알림톡과 같은 내용을 보냅니다.'),A(2,'버튼 - 서류 제출하기',go('파일 제출 페이지를 엽니다.','sf-submit')),fit=960)],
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
 dict(id='detail', title='판매자상세', icon='layout-split', sheets=[d_info, d_doc, d_biz, d_ins, d_pay, d_memo]),
 dict(id='submit', title='판매자 파일제출', icon='phone', sheets=[f_send, f_sub])])
(R/'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
N = lambda n, t: (R/f'notes/{n}.html').write_text(t, encoding='utf-8')
T = lambda h, rows: '<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table></div>\n'
L = lambda *rows: '<div class="plist">' + ''.join(f'<div class="plist-row"><span class="plist-k">{k}</span><div class="plist-v">{v}</div></div>' for k, v in rows) + '</div>\n'
s = lambda t: f'<strong>{t}</strong>'
N('ov-flow', T(['단계','시스템이 하는 일','담당자가 하는 일','다음 단계'], [
 [s('서명대기'),'계약서 발송, 재안내','발송실패·장기미회신 확인, 메일·우편 계약서 등록','서명과 서류 제출이 끝나면 자동으로 서류확인'],
 [s('서류확인'),'계약서와 판매자 매칭, AI 서류 검사','AI가 판단하지 못한 서류 확인, 파일재요청','검사 통과 또는 검토완료 시 업종심사'],
 [s('업종심사'),'AI 업종 조사','승인, 보증보험 요청, 거절 중 결정','승인·거절은 심사완료, 요청은 보증보험'],
 [s('보증보험')+'<br>필요한 판매자만','동의 안내, SGI 신청, 가입 확인','금액·기간 결정, 동의하지 않은 판매자 확인','가입이 확인되면 자동으로 심사완료'],
 [s('심사완료'),'정산 반영, 보증보험 만료 확인','정산 변경, 갱신·미갱신 결정, 재심사','-']]))
N('ov-status', T(['처리상태','누구 차례','사유 (시스템이 자동 표시)'], [
 [s(RV),'담당자','발송실패, 장기미회신, 판독불가, 정보불일치, 서명자불일치, 업종확인, 조사실패, 신규필요, 증액필요, 갱신확인, 신청오류, 반영실패'],
 [s(AP),'담당자 (승인만 하면 됨)','-'],[s(WT),'판매자','서명대기, 파일재요청, 동의대기'],[s(AU),'시스템, SGI','AI서류검사, AI업종조사, SGI심사중']]))
N('ov-settle', T(['정산여부','기준','사유'], [[s(OK),'업종심사에서 승인했거나 보증보험 가입이 확인된 판매자','-'],[s(NO),'정산이 나가지 않는 판매자','시스템 지정: 심사미완료, 보증보험가입필요, 보증보험기간만료<br>담당자 선택: 심사거절, 민원 확인 등<br>기타: 직접 입력']]))
N('policy-list', L(('공통 구성','검색 조건과 컬럼은 모든 탭이 같습니다. 체크박스와 선택승인은 업종심사에만 표시합니다.'),('탭 이동','단계가 바뀌면 이전 탭에서 사라지고 다음 탭에 표시됩니다.'),('보증보험 탭','이용 중인 판매자에게 보증보험 업무가 생기면 심사완료와 함께 표시하고, 업무가 끝나면 보증보험 탭에서만 사라집니다. 보증보험이 필요 없는 판매자는 표시하지 않습니다.'),('기본 정렬','검토필요·승인대기 → 회신대기 → 자동처리중, 같은 상태에서는 오래된 순'),('빈 값','값이 없는 항목은 하이픈(-)으로 표시합니다.'),('동시 처리','다른 담당자가 먼저 처리했으면 최신 상태를 다시 불러오고 안내합니다.')))
N('policy-register', L(('등록 대상','우편 계약서, 자동으로 들어오지 않은 유캔싸인·메일 계약서'),('유캔싸인 발송 후 접수','가입할 때 유캔싸인을 보냈더라도 메일·우편 계약서를 먼저 받으면 그 계약서로 진행하고 유캔싸인 재안내를 중단합니다.'),('검사','자동 접수와 같은 AI 서류 검사를 거칩니다.'),('기록','접수 경로, 등록한 담당자, 일시를 남깁니다.')))
N('policy-assign', L(('자동 지정','유캔싸인·메일 계약서의 등록번호, 상호, 전화번호, 이메일로 판매자를 찾아 1명이면 자동으로 지정합니다.'),('판매자미확인','일치하는 판매자가 없거나 2명 이상인 계약서입니다.')))
N('policy-detail', L(('구성','탭과 항목은 모든 단계에서 같습니다. 값이 없으면 하이픈(-), 목록이 비어 있으면 “데이터가 없습니다.”로 표시합니다.'),('버튼','위치를 바꾸거나 숨기지 않고, 쓸 수 없으면 비활성으로 표시합니다.'),('기본 탭','서명대기·서류확인은 계약·서류, 업종심사는 업종심사, 보증보험은 보증보험, 심사완료는 기본정보를 먼저 엽니다.')))
N('policy-doc', L(('첨부 파일만 잘못됨','파일재요청으로 해당 파일만 다시 받습니다.'),('계약서 내용·서명자가 잘못됨','계약서를 재발송합니다. 서명대기로 돌아갑니다.'),('다른 판매자의 계약서','판매자 변경으로 옮깁니다.'),('자동 요청','AI가 잘못된 파일이라고 확실히 판단하면 파일재요청을 자동으로 보냅니다. 판독불가는 담당자가 먼저 확인합니다.')))
N('policy-biz', L(('승인대기','AI가 보증보험이 필요 없다고 판단해도 담당자가 승인해야 심사완료로 이동합니다.'),('재심사','심사완료 판매자를 업종심사로 되돌리고 정산불가(심사미완료)로 바꿉니다.')))
N('policy-ins', L(('가입 확인','SGI 가입이 확인되면 담당자 승인 없이 심사완료, 정산가능으로 바뀝니다.'),('기간만료','만료되면 정산불가(보증보험기간만료)로 바뀝니다. 갱신과 미갱신은 매출과 관계없이 담당자가 확인하고 정합니다.'),('단계 유지','심사완료 판매자는 증액·갱신을 진행해도 진행단계를 바꾸지 않습니다.')))
N('policy-pay', L(('사유','정산불가로 바꾸려면 사유가 필요합니다.'),('반영 실패','결제 시스템에 반영되지 않으면 이전 값을 유지하고 검토필요(반영실패)로 표시합니다.')))
N('policy-submit', L(('발송','담당자가 파일재요청을 누르면 알림톡과 이메일로 보냅니다.'),('링크','요청마다 새로 만들고 해당 판매자의 요청 파일만 표시합니다. 제출하면 닫힙니다.')))
print(len(P), '화면')
