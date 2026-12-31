#!/usr/bin/env python3
"""페이앱 운영센터 화면정의서 원본: 화면 HTML(pages/*.html), spec.json, 정책(notes/*)을 만든다.
사용: python3 ui/build.py 실행 후 레포 루트에서 node tools/build.mjs doc fantalk-payapp-agent v1.2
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
INS = {'가입필요': 'o', '증액필요': 'o', '만료예정': 'o', '기간만료': 'red', '가입완료': 'k'}
# ───────── 예시 판매자
SURN = '윤서문안홍최배이임강오김조박한남신권양노유하구정'
def S(k, no, rep, addr, joined, stage, st, why, ok, okwhy='', ins='', amt='', exp='', sale='', memo='', by=''):
    return dict(k=k, n=f'판매자{k}', id=f'sample{no:02d}', rep=rep, no=f'123-45-678{no:02d}', acct=f'123-4567-{no:02d}', ftel=f'010-0000-00{no:02d}', fem=f's{no:02d}@sample.com', frep=rep.replace('*','서'), tel=f'010-****-00{no:02d}', em=f's{no:02d}****@sample.com', addr=addr, joined=joined, stage=stage, st=st, why=why, ok=ok, okwhy=okwhy, ins=ins, amt=amt, exp=exp, sale=sale, memo=memo, by=by)
D = {x['k']: x for x in [
 S('V',19,'윤*아','서울 마포구 양화로','2026-12-18','서명대기',RV,'서명기간만료',NO,B4,memo='다른 이메일로 다시 보냄',by='담당자B · 2026-12-28 09:20'),
 S('U',20,'서*윤','광주 북구 첨단로','2026-12-27','서명대기',RV,'발송실패',NO,B4,memo='이메일 주소 확인 중',by='담당자B · 2026-12-28 09:05'),
 S('W',21,'문*호','서울 송파구 올림픽로','2026-12-27','서명대기',WT,'서명대기',NO,B4),
 S('X',22,'안*정','경기 수원시 광교로','2026-12-26','서명대기',WT,'서명대기',NO,B4,sale='42,000원'),
 S('A',1,'홍*동','서울 강남구 테헤란로','2026-12-18','서류확인',RV,'판독불가',NO,B4,memo='통장 예금주 확인 중',by='담당자B · 2026-12-28 09:42'),
 S('E',5,'최*진','충남 천안시 불당로','2026-12-11','서류확인',RV,'정보불일치',NO,B4,sale='118,000원',memo='사업자번호 다시 확인',by='담당자B · 2026-12-27 14:25'),
 S('N',13,'배*린','서울 영등포구 여의대로','2026-12-20','서류확인',WT,'서류재요청',NO,B4,memo='통장 사본 다시 요청함',by='담당자B · 2026-12-27 11:10'),
 S('M',12,'문*석','대구 수성구 달구벌대로','2026-12-27','서류확인',AU,'AI서류검사',NO,B4),
 S('F',6,'정*우','경기 성남시 판교로','2026-12-15','업종심사',RV,'업종확인',NO,B4,memo='환불 기준 확인 필요',by='담당자A · 2026-12-27 15:02'),
 S('C',3,'이*영','서울 은평구 은평로','2026-12-16','업종심사',AP,'',NO,B4),
 S('K',10,'임*아','강원 춘천시 춘천로','2026-12-14','업종심사',AP,'',NO,B4,sale='86,000원'),
 S('L',11,'서*라','서울 성동구 성수이로','2026-12-26','업종심사',AU,'AI업종조사',NO,B4),
 S('I',24,'권*지','서울 마포구 월드컵로','2026-12-19','업종심사',WT,'업종증빙요청',NO,B4,memo='매장 사진 요청함',by='담당자A · 2026-12-28 09:15'),
 S('J',9,'강*수','부산 해운대구 센텀로','2026-12-20','보증보험',WT,'동의대기',NO,B4,'가입필요','5,000만 원','',memo='조건 협의 완료',by='담당자A · 2026-12-28 10:05'),
 S('Y',17,'구*민','서울 강동구 천호대로','2026-12-12','보증보험',AU,'SGI심사중',NO,B4,'가입필요','3,000만 원'),
 S('Z',40,'하*연','대전 서구 둔산로','2026-12-10','보증보험',RV,'SGI보완요청',NO,B4,'가입필요','2,000만 원'),
 S('O',41,'노*아','서울 광진구 능동로','2026-12-11','보증보험',RV,'증권등록대기',NO,B4,'가입완료','2,000만 원','2028-12-27'),
 S('G',7,'오*정','대전 유성구 대학로','2026-03-11','심사완료',RV,'한도초과',NO,'보증보험가입필요','증액필요','1,000만 원','2027-08-30','14,200,000원','2,000만 원으로 협의','담당자C · 2026-12-28 09:40'),
 S('H',8,'윤*호','인천 남동구 인하로','2026-10-17','심사완료',RV,'기준초과',OK,'','가입필요','','','7,200,000원','금액 안내함','담당자C · 2026-12-27 17:09'),
 S('B',2,'김*수','서울 서초구 서초대로','2026-01-19','심사완료',RV,'갱신확인',OK,'','만료예정','1,000만 원','2027-01-20','5,310,000원','1월 초 연락 예정','담당자C · 2026-12-26 13:30'),
 S('P',14,'조*현','전북 전주시 효자로','2025-12-19','심사완료',RV,'갱신확인',OK,'','기간만료','1,000만 원','2026-12-20','1,310,000원','갱신 의사 확인 중','담당자C · 2026-12-24 10:00'),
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
        D[k] = S(k, i, SURN[i % len(SURN)] + '*' + SURN[(i*5) % len(SURN)], AD[i % 6], f'{ym}-{13-i%12:02d}', stage, st, why, ok, okwhy, **kw); keys.append(k)
    return keys
def cell(a, sub=''): return f'<span class="e">{a or "-"}</span>' + (f'<span class="sub">{sub}</span>' if sub else '')
# 폭은 디자인시스템 표 토큰(xs 96 · sm 120 · md 160 · lg 192)만 쓰고 AI 업종조사가 남는 폭(최소 240)을 채운다
COLS = [('판매자정보','md'),('사업자정보','lg'),('가입일','xs'),('진행단계','xs'),('처리상태','sm'),('정산여부','sm'),('보증보험상태','sm'),('30일 매출','sm'),('AI 업종조사',''),('최근메모','md')]
MG = ('관리','sm')
G_ = '실물 상품을 파는 일반 상거래입니다.'
AIS = {'K':('도자기 그릇 · 홈페이지',G_), 'C':('여성 의류 · 블로그',G_), 'F':('온라인 강의 · 홈페이지','월 정기결제로 판매하며 환불 기준 확인이 필요합니다.'), 'I':('인테리어 소품 · 인스타그램','판매 상품을 확인할 수 없습니다.'),
 'J':('회원권 · 홈페이지','6개월 이상 회원권을 선결제로 판매합니다.'), 'Y':('여행 상품 · 홈페이지','결제 후 이용까지 기간이 깁니다.'), 'Z':('온라인 강의 · 블로그','무형 상품을 정기결제로 판매합니다.'), 'R':('취급 제한 상품 · 블로그','취급이 제한된 상품을 판매합니다.')}
AIG = ['생활용품','식품','의류','화장품','문구','반려동물 용품']
def ais(k):
    """서류확인을 마치고 AI 업종조사가 끝난 판매자만 값이 있다"""
    r = D[k]
    if r['stage'] in ('서명대기','서류확인') or r['why'] == 'AI업종조사': return None
    n = int(r['no'][-2:]); return AIS.get(k) or (f'{AIG[n%6]} · {["홈페이지","블로그","인스타그램"][n%3]}', G_)
# 목록에서 바로 처리할 수 있는 일. 원본이나 상세 내용을 봐야 하는 일은 넣지 않는다
def manage(r):
    w = r['why']
    if w in ('발송실패','서명기간만료'): return ['계약서 재발송']
    if r['stage'] == '업종심사' and r['st'] in (AP, RV): return ['승인','보증보험 신청']
    if w == '동의대기': return ['동의완료 처리']
    if w == '증권등록대기': return ['증권등록처리']
    if w in ('SGI보완요청','기준초과','한도초과','갱신확인'): return ['보증보험 신청']
    return ['정산 변경'] if r['stage'] == '심사완료' else []
# 컬럼 설정에서 추가할 수 있는 항목
EX = [('사업자 구분','sm'),('최근 접속일','xs'),('서류 접수일시','md'),('정산 은행','lg')]
def grid(keys, m=None, sel=None, allc=False):
    COL = ([(n, w or 280) for n, w in COLS] + EX if allc else COLS) + [MG]  # AI 업종조사는 최소 240. 미리보기에서 기본 컬럼과 같은 폭(280)으로 맞춘다
    m = m or {}; h = (f'<table class="stk mg" style="width:{sum(w if isinstance(w, int) else dict(xs=96,sm=120,md=160,lg=192)[w] for _, w in COL)}px">' if allc else f'<table class="mg{" pick" if sel is not None else ""}">') + '<colgroup>' + ('<col style="width:32px">' if sel is not None else '') + ''.join(f'<col style="{f"width:{w}px" if isinstance(w, int) else f"width:var(--col-{w})" if w else ""}">' for _, w in COL) + '</colgroup><thead><tr>'
    if sel is not None: h += '<th><span class="ck"></span></th>'
    h += ''.join(f'<th{" class=num" if n=="30일 매출" else ""}>{n}{" ↓" if n=="가입일" else ""}</th>' for n, _ in COL) + '</tr></thead><tbody>'
    def td(k, f, inner, cls=''):
        n = m.get(f + ':' + k); return M(n, inner, 'td', cls) if n else f'<td class="{cls}">{inner}</td>'
    for k in keys:
        r = D[k]
        h += '<tr>' + ('' if sel is None else f'<td><span class="ck {"y" if k in sel else "" if r["st"]==AP else "d"}">{"✓" if k in sel else ""}</span></td>')
        t3 = lambda a, x, y: f'{a}<span class="sub" title="{x}">{x}</span><span class="sub" title="{y}">{y}</span>'
        h += td(k,'name',t3(f'<span class="e"><span class="lk">{r["n"]}</span> · {r["id"]}</span>', r['tel'], r['em'])) + td(k,'biz',t3(f'<span class="e">{r["n"]} 상사 · {r["rep"]}</span>', r['no'], r['addr'])) + td(k,'join',r['joined']) + td(k,'stage',r['stage'])
        h += td(k,'st',(c(r['st'], ST[r['st']]) if r['st'] else '-') + (f'<span class="sub">{r["why"]}</span>' if r['why'] else ''))
        h += td(k,'ok',c(r['ok'], 'k' if r['ok']==OK else 'x') + (f'<span class="sub" title="{r["okwhy"]}">{r["okwhy"]}</span>' if r['okwhy'] else ''))
        h += td(k,'ins',(c(r['ins'], INS[r['ins']]) if r['ins'] else '-') + ''.join(f'<span class="sub">{x}</span>' for x in (r['amt'], r['exp']) if x))
        h += td(k,'sale',r['sale'] or '-','num') + td(k,'ai',cell(f'<span title="{ais(k)[1]}">{ais(k)[0]}</span>', ais(k)[1]) if ais(k) else '-') + td(k,'memo',cell(r['memo'], r['by'].split(' · ')[-1])) + (''.join(f'<td>{x or "-"}</td>' for x in ('사업자(개인)', '2026-12-28', '' if r['stage']=='서명대기' else r['joined']+' 14:20', f'샘플은행 123-****-{r["no"][-2:]}')) if allc else '') + td(k,'mg','<span class="mgb">' + ''.join(f'<span class="btn">{x}</span>' for x in manage(r)) + '</span>' if manage(r) else '-') + '</tr>'
    return h + '</tbody></table>'
TABS = [('전체',''),('서명대기',14),('서류확인',9),('업종심사',14),('보증보험',12),('심사완료','')]
TOT = {'전체':'1,288','서명대기':'31','서류확인':'26','업종심사':'20','보증보험':'27','심사완료':'1,204'}
# 탭에서 쓰지 않는 검색 조건: (처리상태, 정산여부, 보증보험상태). '*'는 조건 전체
OFF = {'전체':((),(),()), '서명대기':((AP,AU),'*','*'), '서류확인':((AP,),'*','*'), '업종심사':((),'*','*'), '보증보험':((AP,),(),()), '심사완료':((AP,),(),())}
def pills(on, *a, off=()): return ''.join(f'<span class="pill{" off" if off=="*" or x in off else " on" if x==on else ""}">{x}</span>' for x in ('전체',)+a)
def shell(main, over=''): return f'''<div class="fit"><div class="app"><div class="top"><b>페이앱 운영센터</b><span class="btn">페이앱 ▾</span><span class="sp"></span><span>담당자A</span><span class="btn">로그아웃</span></div><div class="wrap"><div class="lnb"><div class="on">판매자통합관리</div><div>결제취소관리</div><div>문의</div><div>현황</div><div>설정</div></div><div class="main">{main}</div></div>{over}</div></div>'''
def lst(tab, keys, m=None, sel=None, note=False, over='', pop='', allc=False):
    """목록 화면. m: {부위 이름: 번호}"""
    keys = sorted(keys, key=lambda k: D[k]["joined"], reverse=True)
    m = m or {}; q = lambda k, h, cls='', st='': M(m[k], h, 'div', cls, st) if k in m else f'<div class="{cls}" style="{st}">{h}</div>'
    tabs = ''.join(f'<span class="t{" on" if t==tab else ""}">{t}{f"<span class=cnt>{n}</span>" if n else ""}</span>' for t, n in TABS)
    f1 = q('date', '<span class="l">가입일</span><span class="inp ph" style="width:116px">시작일</span>~<span class="inp ph" style="width:116px">종료일</span>' + ''.join(f'<span class="btn">{x}</span>' for x in ['당일','3일','일주일','1개월','2개월','3개월','6개월']), 'g')
    f0 = q('stg', '<span class="l">진행단계</span>' + pills('전체', *[t for t, _ in TABS[1:]]), 'g') if tab == '전체' else ''
    f2 = q('st', '<span class="l">처리상태</span>' + pills('전체', RV, AP, WT, AU, off=OFF[tab][0]), 'g')
    f3 = q('ok', '<span class="l">정산여부</span>' + pills('전체', OK, NO, off=OFF[tab][1]), 'g')
    f4 = q('ins', '<span class="l">보증보험상태</span>' + pills('전체', *INS, off=OFF[tab][2]), 'g')
    f5 = q('q', '<span class="l">검색어</span><span class="inp ph" style="width:360px">판매자명, 아이디, 전화번호, 사업자등록번호</span><span class="btn p">검색</span><span class="btn">초기화</span>', 'g')
    n = q('note', '<b>판매자미확인 3건</b><span>어느 판매자의 서류인지 확인이 필요합니다.</span><span class="sp"></span><span class="btn">판매자 지정</span>', 'note') if note else ''
    if sel is None: left = f'<span>총 <b>{TOT[tab] if keys else 0}</b>명</span>'
    else: left = q('sel', f'<span>선택 <b style="color:var(--link-deep)">{len(sel)}</b> / 총 <b>{TOT[tab]}</b>명</span><span class="btn p">선택승인</span>', 'g')
    bar = f'<div class="bar">{left}<span class="sp"></span>{q("size", "50개 보기 ▾", "btn")}<div style="position:relative">{q("col", "컬럼 설정", "btn")}{pop}</div></div>'
    return shell(f'<div class="tabs">{q("tabs", tabs, "g", "gap:32px")}<span class="sp"></span>{q("add", "서류 수동등록", "btn b")}</div><div class="find">{f1}{f5}{f2}{f3}{f4}{f0}</div>{n}{bar}<div class="scr">{grid(keys, m, sel, allc) if keys else "<div class=none>" + M(m["none"], "데이터가 없습니다.", "span") + "</div>"}</div>{q("page", "<span>‹</span><span class=on>1</span>" + ("<span>2</span><span>3</span>" if keys else "") + "<span>›</span>", "pg")}', over)
BIG, SUB = 1200, 560  # 모달 폭은 두 가지만 쓴다 (알림 360은 .al)
def pop(title, body, foot, w=SUB, cls=''): return f'<div class="dim"><div class="pop {cls}" style="width:{w}px"><div class="hd">{title}<span class="sp"></span><span class="cl">✕</span></div><div class="bd">{body}</div><div class="ft">{foot}</div></div></div>'
def alert(t, n1=1, n2=2, btn='확인'): return f'<div class="dim"><div class="pop al">{M(n1, t, "div", "tx")}<div class="ft">{b("취소","w")}{b(btn,"p w",n2)}</div></div></div>'
# 모든 표는 디자인시스템 컬럼 토큰만 쓴다. 여기 없는 컬럼(내용·사유 등)은 남는 폭을 나눠 쓴다. 처리자·일시는 항상 오른쪽 끝에 둔다
CW = {t: w for w, l in dict(
  xs='확인 열기 방법 결과 검사결과 처리결과 처리자 사용여부 수수료 정산일 진행단계 판매자 판매자명 보증기간 만료일 접수_경로 제출_횟수',
  sm='구분 항목 사업자등록번호 전화번호 보증금액 변경_전 변경_후 지정할_판매자',
  md='일시 접수일시 발송일시 확인일시 처리일시').items() for t in l.replace(' ', '|').replace('_', ' ').split('|')}
def tb(heads, rows, tight=True, on=None):
    h = f'<table class="{"tight" if tight else ""}"><colgroup>' + ''.join(f'<col style="{"width:44px" if not t else f"width:var(--col-{CW[t]})" if t in CW else ""}">' for t in heads) + '</colgroup><thead><tr>' + ''.join(f'<th>{t}</th>' for t in heads) + '</tr></thead><tbody>'
    return h + (''.join(f'<tr class="{"on" if i==on else ""}">' + ''.join(f'<td>{x or "-"}</td>' for x in r) + '</tr>' for i, r in enumerate(rows)) or f'<tr><td colspan="{len(heads)}" style="height:80px;text-align:center;color:var(--body)">데이터가 없습니다.</td></tr>') + '</tbody></table>'
def box(heads, rows, on=None): return f'<div class="box">{tb(heads, rows, on=on)}</div>'
def kv(*p, one=False, k3=False):
    n = 1 if one else 3 if k3 else 2; last = len(p)-1; low = last//n*n  # low부터 마지막 줄
    z = lambda i: ' class=z' if i >= low else ''
    return f'<div class="kv{" o1" if one else " o3" if k3 else ""}">' + ''.join(f'<div{z(i)}>{k}</div><div{z(i)}{f" style=grid-column:{2*(i%n)+2}/-1" if i==last and len(p)%n else ""}>{v or "-"}</div>' for i, (k, v) in enumerate(p)) + '</div>'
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
KEYS = {'서명대기': fill('WUVX','서명대기',WT,'서명대기'), '서류확인': fill('EANM','서류확인',AU,'AI서류검사'), '업종심사': fill('KFCLI','업종심사',AU,'AI업종조사'),
 '보증보험': fill('OZHGJYBP','심사완료',RV,'갱신확인',ok=OK,okwhy='',ym='2025-11',ins='만료예정',amt='1,000만 원',exp='2027-01-25',sale='3,240,000원'), '심사완료': fill('BDQGPRT','심사완료','','',ok=OK,okwhy='',ym='2025-10',sale='1,870,000원')}
P = {}
def A(n, t, *l, **k): return dict(n=n, title=t, lines=list(l), **k)
def go(t, sheet, state=None, label='화면 보기'): return dict(t=t + ' ', go=dict(sheet=sheet, label=label, **({'state': state} if state else {})))
def SCR(id, label, html, *an, fit=W, modal=False, alarm=False, of=None):
    P[id] = html; x = dict(icon='modal') if modal else dict(group='알림') if alarm else dict(caseOf=of) if of else {}
    return dict(id=id, label=label, **x, html=f'pages/{id}.html', css='ui/pages.css', fit=fit, annotations=list(an))
def CS(n, t, cases, *l): return dict(A(n, t, *l), cases=[dict(label=x, **(dict(state=y) if y else {})) for x, y in cases])
Q = lambda k, v: dict(k=k, v=v)
def F(label, sheet, state, n): return dict(label=label, sheet=sheet, state=state, n=n)
# 사용자 흐름은 업무별 묶음이며 모든 화면에 같은 목록을 넣는다(다른 탭으로 이동해도 흐름이 유지된다). label은 문서 전체에서 중복 없이 쓴다
FLOW = [
 dict(name='서명·서류확인', steps=[F('계약서를 자동 발송하고 판매자 서명을 기다림','sl-list','sign',3),F('서명이 끝나면 AI가 서류 검사, 통과하면 업종심사로 자동 이동','sd-doc','doc-auto',1),F('AI가 판단하지 못한 서류는 담당자가 원본과 비교','sd-doc','d-doc',4),F('문제가 없으면 직접확인 후 검토완료','sd-doc','d-doc',5)]),
 dict(name='서류 재요청', steps=[F('다시 받을 서류와 사유를 선택해 요청','sd-doc','request',3),F('판매자가 알림톡·이메일로 안내를 받음','sf-send','talk',2),F('판매자가 서류를 다시 제출','sf-submit','one',2),F('AI가 다시 검사하고 담당자가 새 파일 확인','sd-doc','d-doc',3)]),
 dict(name='메일·우편 서류 접수', steps=[F('메일로 온 서류는 판매자를 자동으로 찾아 지정','sl-list','doc',1),F('찾지 못한 서류는 담당자가 판매자 지정','sl-assign','assign',4),F('지정한 서류를 저장하면 AI 서류 검사 시작','sl-assign','assign',6),F('우편 서류는 담당자가 스캔해 등록','sl-register','reg',5)]),
 dict(name='업종심사', steps=[F('AI가 업종을 자동으로 조사','sd-biz','biz-auto',1),F('문제가 없는 판매자는 목록에서 선택승인','sl-list','biz',1),F('확인이 필요한 판매자는 담당자가 통화','sd-biz','d-biz',1),F('보증보험이 필요하면 금액과 기간을 정해 신청','sd-biz','biz-ins',3),F('이용할 수 없는 업종이면 거절','sd-biz','reject',3)]),
 dict(name='업종증빙 요청', steps=[F('업종을 확인할 자료를 선택해 요청','sd-biz','biz-ev',3),F('판매자가 사진이나 판매 페이지 주소를 제출','sf-submit','one',1),F('제출한 자료를 확인하고 거절, 보증보험 신청, 승인 중 처리','sd-biz','d-biz',3)]),
 dict(name='보증보험 가입', steps=[F('신청하면 판매자에게 동의 안내를 자동 발송','sd-ins','d-ins',2),F('판매자가 SGI에서 동의한 뒤 동의완료를 누름','sf-agree','agr',3),F('시스템이 SGI에 신청서를 보내고 가입 여부 조회','sd-ins','ins-sgi',1),F('가입이 확인되면 증권등록대기로 자동 변경','sd-ins','ins-cert',2),F('증권등록처리하면 심사완료, 정산가능','sd-ins','cert-al',2),F('SGI가 거절하거나 판매자가 포기하면 거절','sd-ins','ins-rej',2)]),
 dict(name='이용 중 증액·갱신', steps=[F('기준초과·한도초과·만료예정·기간만료 판매자 확인','sd-ins','ins-need',1),F('필요하면 다시 신청하고 동의 안내부터 진행','sd-ins','insreq',3),F('갱신하지 않으면 미갱신 처리','sd-ins','norenew',2),F('정산을 막아야 하면 정산 변경','sd-pay','settle',4)]),
 dict(name='결제취소 매칭', steps=[F('판매자가 페이앱에서 취소 요청','cl-req','creq',6),F('입금이 들어오면 자동 매칭, 정하지 못하면 매칭대기','cl-dep','cdep',6),F('담당자가 후보를 선택해 매칭확정','cd-dep','cd-match',6)]),
 dict(name='페이앱으로 보내기', steps=[F('매칭이 맞는지 일치항목 확인','cd-pay','cp-send',2),F('전송대기를 선택해 한 번에 보냄','cl-req','creq',5),F('페이앱에서 승인하면 취소완료','cd-pay','cp-appr',1),F('보내지 못한 건은 다시 보내기 또는 환급등록','cd-pay','cp-fail',2)]),
 dict(name='결제취소 판매자 확인', steps=[F('같은 금액 취소요청이 여러 건이면 판매자에게 알림톡 발송','sf-pick','ptalk',1),F('판매자가 취소할 결제 선택','sf-pick','pick',2),F('24시간 동안 답이 없으면 담당자가 처리','cd-pay','cp-ask',1)]),
 dict(name='부족입금', steps=[F('부족금액을 판매자에게 자동 안내','sf-pick','short',1),F('추가 입금이 들어오면 담당자가 매칭 처리','cd-pay','cp-short',3)]),
 dict(name='환급', steps=[F('초과입금은 취소완료 후 자동 등록','cl-ref','cref',5),F('그 외 환급은 담당자가 환급등록','cd-dep','refreg',5),F('지출결의서 출력','cl-ref','refslip',4),F('송금 후 선택환급완료','cl-ref','cref',3)]),
 dict(name='취소요청도 환급도 없는 입금', steps=[F('입금정보에서 수기처리 선택','cd-dep','cd-match',3),F('사유 입력 후 종료','cd-dep','manual',2)])]
# 팬톡 개발안에는 있지만 페이앱 개발 검토가 정해지지 않은 항목
# 페이앱에 요청할 것. 근거는 팬톡 PDF 13쪽 '남은 과제' 표에서 '기다리는 답'이 페이앱인 행
def PQ(*ks): return [dict(k='페이앱 개발 확인 (팬톡자료)', v=['**요청:** ' + PR[k][0], '**쓰는 곳:** ' + PR[k][1], f'**근거:** 판매자 업무 기획 점검 13쪽 남은 과제 표, {PR[k][2]} 행']) for k in ks]
PR = {
 'mail': ('담당자가 고친 이메일을 페이앱 판매자 정보에도 저장','계약서 재발송','2순위 계약서 발송'),
 'ok':   ('운영센터에서 정산가능으로 바꾸면 페이앱에도 자동으로 반영','승인, 선택승인, 정산 변경','3순위 정산 가능'),
 'cert': ('증권등록처리 시 페이앱에 증권 등록과 정산가능을 자동으로 반영하고 결과를 받기','버튼 증권등록처리, 사유 증권등록대기','3순위 정산 가능'),
 'over': ('이용 중 한도를 넘은 판매자를 페이앱에서 자동으로 받기','처리상태 기준초과·한도초과','3순위 정산 불가'),
}
def sheet(id, tab, title, path, icon, pc=None, mobile=None, **bl):
    dv = {}
    if pc: dv['pc'] = dict(states=pc)
    if mobile: dv['mobile'] = dict(states=mobile)
    return dict(id=id, tab=tab, title=title, menuPath=path, icon=icon, devices=dv, blocks=dict(bl, flow=FLOW))
# ═════════ 1. 판매자통합관리 > 목록
CN = [x for x, _ in COLS]
colpop = '<div class="cs"><div class="hh">컬럼 설정</div>' + M(2, ''.join(f'<div><span class="ck {"y" if t in CN else ""}">{"✓" if t in CN else ""}</span>{t}<span class="h">⠿</span></div>' for t in CN + [x for x, _ in EX] + ['관리']).replace('<span class="ck "></span>관리','<span class="ck y">✓</span>관리'), 'div', 'li') + M(3, '<span class="btn">기본값으로</span><span class="btn p">적용</span>', 'div', 'ff') + '</div>'
LW = 1796  # 목록은 모든 컬럼이 가로 스크롤 없이 보이는 폭으로 그린다
sh_list = sheet('sl-list','목록','판매자 목록','판매자통합관리','grid',[
 SCR('all','전체', lst('전체', list('UJAFHGBPDQ'), {'tabs':1,'date':2,'q':3,'st':4,'ok':5,'ins':6,'stg':7,'note':8,'size':9,'col':10,'name:A':11,'st:J':12,'ok:G':13,'ins:B':14,'ai:F':15,'memo:F':16,'mg:J':17,'add':18,'page':19}, note=True),
  A(1,'단계 탭','해당 단계 판매자만 표시함. 검색 조건은 유지, 이동한 탭에서 쓰지 않는 조건만 초기화','숫자: 담당자가 처리할 건수(검토필요 + 승인대기)'),
  A(2,'가입일','날짜 직접 선택 또는 기간 버튼(종료일은 오늘)','기본값: 전체 기간'),
  CS(3,'검색어',[('검색 결과',None),('데이터 없음','empty')],'판매자명, 아이디, 전화번호, 사업자등록번호','초기화: 모든 검색 조건 초기화'),
  A(4,'처리상태','전체 / 검토필요 / 승인대기 / 회신대기 / 자동처리중','복수 선택 가능. 전체 선택 시 나머지 해제'),
  A(5,'정산여부','전체 / 정산가능 / 정산불가'),
  A(6,'보증보험상태','전체 / 가입필요 / 증액필요 / 만료예정 / 기간만료 / 가입완료'),
  A(7,'진행단계','전체 / 서명대기 / 서류확인 / 업종심사 / 보증보험 / 심사완료','복수 선택 가능. 전체 탭에만 표시'),
  A(8,'판매자미확인','판매자를 자동으로 찾지 못한 서류 건수. 전체, 서류확인 탭에 표시, 0건이면 숨김',go('버튼 - 판매자 지정:','sl-assign')),
  A(9,'목록 개수, 정렬','10 / 30 / 50 / 100개 보기, 기본 50개','정렬: 가입일 최신순. 가입일, 30일 매출은 컬럼명 클릭 시 변경'),
  CS(10,'버튼 - 컬럼 설정',[('기본 컬럼',None),('전체 컬럼 적용','colall')],go('표시할 컬럼과 순서 변경','sl-list','col')),
  A(11,'판매자정보, 사업자정보',go('판매자명 클릭 시 판매자 상세 열림','sd-info'),'판매자정보: 판매자명, 아이디, 전화번호, 이메일','사업자정보: 상호명, 대표자명, 사업자등록번호, 주소','길면 말줄임, 마우스 올리면 전체 표시. 가림 처리는 유지'),
  A(12,'처리상태','아랫줄 사유는 시스템 자동 표시. 할 일 없으면 하이픈(-)'),
  A(13,'정산여부','정산불가는 아랫줄에 사유 표시. 심사 전이면 심사미완료'),
  A(14,'보증보험상태','상태, 보증금액, 만료일 세 줄 표시. 없는 값은 생략','보증보험이 필요 없으면 하이픈(-)'),
  A(15,'AI 업종조사',go('판매 상품, 판매 채널, 조사 의견 표시. 클릭 시 업종심사 열림','sd-biz','d-biz'),'길면 말줄임, 마우스 올리면 전체 표시. 조사 전, 조사 중이면 하이픈(-)'),
  A(16,'최근메모',go('마지막 메모 1건과 작성일시. 클릭 시 메모·이력 열림','sd-memo')),
  A(17,'관리',go('목록에서 바로 처리함. 상세와 같은 모달 사용','sd-ins','agree-al'),'할 일 없거나 원본 확인이 필요하면 하이픈(-)'),
  A(18,'버튼 - 서류 수동등록',go('자동 접수되지 않은 서류 등록','sl-register')),
  A(19,'페이지 이동','하단 고정. 목록은 컬럼명 고정, 영역 안에서 스크롤','가로 스크롤 시 판매자정보는 왼쪽, 관리는 오른쪽 고정')),
 SCR('sign','서명대기', lst('서명대기', KEYS['서명대기'], {'st':4,'st:U':1,'st:V':2,'st:W':3,'mg:U':5}),
  A(1,'발송실패',go('계약서 발송 실패. 이메일 수정 후 재발송','sd-doc','resend')),
  A(2,'서명기간만료',go('유캔싸인 서명 유효기간 만료. 기간 연장 후 재발송','sd-doc','resend')),
  A(3,'서명대기','판매자 서명 대기 중. 서명과 서류 제출이 끝나면 서류확인으로 자동 이동'),
  A(4,'검색 조건','비활성: 승인대기, 자동처리중, 정산여부, 보증보험상태'),
  A(5,'관리',go('버튼 - 계약서 재발송: 이메일, 유효기간 수정 후 재발송','sd-doc','resend'))),
 SCR('doc','서류확인', lst('서류확인', KEYS['서류확인'], {'st':5,'note':1,'st:A':2,'st:N':3,'st:M':4}, note=True),
  A(1,'판매자미확인',go('판매자가 정해지지 않아 목록에는 미표시','sl-assign')),
  A(2,'판독불가, 정보불일치',go('AI가 판단하지 못한 서류. 담당자가 원본 확인','sd-doc','d-doc')),
  A(3,'서류재요청','잘못된 서류를 판매자에게 다시 요청함'),
  A(4,'AI서류검사','통과 시 업종심사로 자동 이동'),
  A(5,'검색 조건','비활성: 승인대기, 정산여부, 보증보험상태')),
 SCR('biz','업종심사', lst('업종심사', KEYS['업종심사'], {'st':6,'sel':1,'st:C':2,'st:F':3,'st:L':4,'st:I':5,'ai:F':7,'mg:C':8}, sel=['C','K']),
  A(1,'선택승인',go('승인대기만 선택 가능. 선택 없으면 버튼 비활성','sl-list','bulk')),
  A(2,'승인대기','AI 조사 통과. 담당자 승인만 남음'),
  A(3,'업종확인',go('보증보험 필요 또는 거절 여부를 담당자가 판단','sd-biz','d-biz')),
  A(4,'AI업종조사','조사 완료 시 승인대기 또는 검토필요로 변경'),
  A(5,'업종증빙요청',go('업종 확인 자료를 판매자에게 요청함','sd-biz','biz-wait')),
  A(6,'검색 조건','비활성: 정산여부, 보증보험상태'),
  A(7,'AI 업종조사',go('조사 의견을 보고 목록에서 바로 승인 또는 보증보험 신청 가능','sd-biz','d-biz')),
  A(8,'관리',go('버튼 - 승인: 확인창에서 확인 시 1명 승인','sl-list','bulk'),go('버튼 - 보증보험 신청: 보증금액, 보증기간 입력','sd-biz','biz-ins'),'업종증빙 요청, 거절은 상세에서 처리')),
 SCR('ins','보증보험', lst('보증보험', KEYS['보증보험'], {'st':6,'ins:H':1,'ins:G':1,'st:J':2,'st:O':3,'ins:B':4,'ins:P':5,'mg:J':7}),
  A(1,'가입필요, 증액필요','가입필요: 보증보험 없이 결제 기준을 넘음(기준초과)','증액필요: 가입한 보증금액을 넘음(한도초과)'),
  A(2,'동의대기',go('판매자의 SGI 개인정보 동의 대기 중','sd-ins','d-ins')),
  A(3,'증권등록대기',go('SGI 가입은 끝났고 페이앱에 증권 등록만 남음','sd-ins','ins-cert')),
  A(4,'만료예정','만료 3개월 전부터 표시. 담당자가 갱신 여부 확인'),
  A(5,'기간만료',go('담당자가 갱신 또는 미갱신 결정. 처리 후 이 탭에서 숨김','sd-ins','ins-need')),
  A(6,'검색 조건','비활성: 승인대기'),
  A(7,'관리',go('버튼 - 동의완료 처리: 판매자가 전화로 동의를 알렸을 때 사용','sd-ins','agree-al'),go('버튼 - 증권등록처리: 증권 등록 후 심사완료로 변경','sd-ins','cert-al'),go('버튼 - 보증보험 신청: 신규, 증액, 갱신 신청','sd-ins','insreq'),'거절, 미갱신 처리는 상세에서 처리')),
 SCR('done','심사완료', lst('심사완료', KEYS['심사완료'], {'st':4,'ok:D':1,'ok:R':2,'ok:T':3,'mg:D':5}),
  A(1,'정산가능','정산 진행 중'),
  A(2,'정산불가','아랫줄에 사유 표시'),
  A(3,'기타 사유','직접 입력한 내용 표시. 길면 말줄임, 마우스 올리면 전체 표시'),
  A(4,'검색 조건','비활성: 승인대기'),
  A(5,'관리',go('버튼 - 정산 변경: 정산여부와 사유 변경','sd-pay','settle'))),
 SCR('empty','데이터 없음', lst('전체', [], {'none':3}), of='all'),
 SCR('colall','전체 컬럼 적용', lst('전체', list('UJAFHGBPDQ'), {'col':10}, note=True, allc=True), of='all'),
 SCR('col','컬럼 설정', lst('전체', list('UJAFHGBPDQ'), {'col':1}, note=True, pop=colpop),
  A(1,'버튼 - 컬럼 설정','클릭 시 버튼 아래에 열림. 바깥 클릭 시 저장 없이 닫힘'),
  A(2,'컬럼 목록','체크한 컬럼만 표시, 손잡이를 끌어 순서 변경. 판매자정보, 관리는 해제 불가'),
  A(3,'버튼 - 적용','모든 탭에 적용. 폭 초과 시 가로 스크롤','기본값으로: 처음 구성으로 복원'), modal=True),
 SCR('bulk','선택승인', lst('업종심사', KEYS['업종심사'], sel=['C','K'], over=alert('선택한 2명을 승인하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='선택한 2명을 승인하시겠습니까?')),A(2,'버튼 - 확인','심사완료, 정산가능으로 변경. 실패한 판매자는 목록에 남기고 건수 안내'), alarm=True)],
 policyHtml='notes/policy-list.html', questions=[*PQ('over','ok')])
for x in sh_list['devices']['pc']['states']: x['fit'] = LW; P[x['id']] = P[x['id']].replace('<div class="app">', '<div class="app ls">')
# ═════════ 서류 수동등록 / 판매자 지정 (서로 다른 팝업)
CAND = [('판매자V','판매자V 상사 · 윤*아','123-45-67819','010-****-0019','서명대기'),('판매자W','판매자W 상사 · 문*호','123-45-67821','010-****-0021','서명대기'),('판매자X','판매자X 상사 · 안*정','123-45-67822','010-****-0022','서명대기'),('판매자A','판매자A 상사 · 홍*동','123-45-67801','010-****-0001','서류확인'),('판매자E','판매자E 상사 · 최*진','123-45-67805','010-****-0005','서류확인'),('판매자D','판매자D 상사 · 박*민','123-45-67804','010-****-0004','심사완료'),('판매자Q','판매자Q 상사 · 한*솔','123-45-67815','010-****-0015','심사완료')]
SH = ['','판매자명','상호명 · 대표자명','사업자등록번호','전화번호','진행단계']
def search(q, total, on, n=None, ns=None, h=212, rows=None):
    s = f'<div class="g" style="width:100%"><span class="inp {"f" if q else "ph"}" style="flex:1">{q or "판매자명, 아이디, 전화번호, 사업자등록번호"}</span><span class="btn p">검색</span></div>'
    t = f'<div class="sub" style="margin:10px 0 6px">검색 결과 {total}명</div><div class="scr" style="margin:0;height:{h}px;flex:none">' + tb(SH, [(f'<span class="rd{" y" if i==on else ""}"></span>',)+x for i, x in enumerate(rows or CAND)], on=on) + '</div>'
    return (M(n, s) if n else s) + (M(ns, t) if ns else t)
radio = lambda opts, on: '<div class="g" style="gap:20px">' + ''.join(f'<span class="g"><span class="rd{" y" if x==on else ""}"></span>{x}</span>' for x in opts) + '</div>'
reg = pop('서류 수동등록', f'<div class="two" style="grid-template-columns:3fr 2fr"><div><div class="lb">판매자</div>{search("0100", "328", 0, 1, 2, 420)}</div><div style="display:grid;gap:20px;align-content:start">{M(3, "<div class=lb>접수 경로</div>"+radio(["유캔싸인","메일","우편"],"우편"))}' + M(4, '<div class="lb">파일</div><div class="opt"><div><span class="btn">파일 선택</span><span class="sub">PDF, JPG, PNG</span></div><div>계약서_스캔.pdf <span class="sub">4.2MB</span><span class="sp"></span>✕</div><div>통장사본.jpg <span class="sub">1.1MB</span><span class="sp"></span>✕</div></div>') + '</div></div>', b('취소') + b('등록','p',5), BIG)
sh_reg = sheet('sl-register','서류 수동등록','서류 수동등록','판매자통합관리 > 서류 수동등록','doc-check',[SCR('reg','등록', lst('서명대기', KEYS['서명대기'], over=reg),
  A(1,'판매자 검색','2자 이상 입력 후 검색. 전화번호는 4자리 이상'),
  A(2,'검색 결과','20명씩 이어서 조회. 1명 선택','결과 없음: “데이터가 없습니다.”'),
  A(3,'접수 경로','유캔싸인 / 메일 / 우편 중 선택'),
  A(4,'파일','복수 첨부 가능. 서류 종류는 AI가 구분','같은 종류의 서류가 있으면 최근 파일로 교체. 이전 파일은 제출서류에 보관'),
  A(5,'버튼 - 등록','서류확인, 자동처리중(AI서류검사)으로 변경. 유캔싸인 계약서 발송 중단'))],
 policyHtml='notes/policy-register.html', questions=[Q('파일 제한','파일당 최대 용량, 개수 개발 확인 후 결정')])
def plain(over, h):
    """세부 모달을 띄운 화면은 뒤쪽 모달의 번호를 지운다"""
    return re.sub(r' data-n="\d+"', '', re.sub(r'<span class="n">\d+</span>', '', h)).replace('mark in', '') if over else h
rj = lambda items, n, t: M(n[0], '<div class="lb">사유</div>' + opt(items, [len(items)-1])) + M(n[1], f'<span class="inp f" style="width:100%">{t}</span><div class="sub" style="text-align:right;margin-top:4px">{len(t)} / 100</div>')
def asgdone():
    rows = [('판매자K 상사',c('지정','k'),'판매자K','담당자B','2026-12-27 16:40'),('판매자C 상사',c('지정','k'),'판매자C','시스템','2026-12-26 11:20'),('샘플몰 상사',c('반려','x'),'가입하지 않은 판매자','담당자B','2026-12-24 17:05'),('판매자D 상사',c('반려','x'),'기타: 우편으로 접수함','담당자A','2026-12-23 10:11')]
    left = '<div class="seg2"><span>미확인 3</span><span class="on">처리완료</span></div>' + M(1, '<div class="scr" style="margin:0;height:470px">' + tb(['상호명','처리결과','판매자 / 사유','처리자','처리일시'], rows, on=2) + '</div>')
    right = M(2, '<div class="sh"><b>서류 정보</b><span class="sp"></span><span class="btn">원본 보기</span></div>' + kv(('상호명','샘플몰 상사'),('대표자명','강서우'),('사업자등록번호','123-45-67899'),('전화번호','010-0000-0099'),('접수 경로','메일'),('접수일시','2026-12-24 09:30'),one=True))
    return lst('서류확인', KEYS['서류확인'], note=True, over=pop('판매자 지정', f'<div style="display:grid;grid-template-columns:680px 1fr;gap:24px"><div>{left}</div><div>{right}</div></div>', '<span class="sp"></span>' + b('닫기'), BIG))
def assign(done, over='', fin=False):
    pend = [('판매자V 상사',c('판매자V','k') if done else '-','메일','2026-12-28 08:51'),('판매자E 상사','-','유캔싸인','2026-12-27 19:12'),('샘플 상사','-','메일','2026-12-27 14:30')]
    cur = 1 if done else 0
    left = M(1, '<div class="seg2"><span class="on">미확인 3</span><span>처리완료</span></div><div class="scr" style="margin:0;height:470px">' + tb(['상호명','지정할 판매자','접수 경로','접수일시'], pend, on=cur) + '</div>')
    doc = (('상호명','판매자E 상사'),('대표자명','최서진'),('사업자등록번호','123-45-67805'),('전화번호','010-0000-0005')) if done else (('상호명','판매자V 상사'),('대표자명','윤서아'),('사업자등록번호','123-45-67819'),('전화번호','010-0000-0033'))
    right = M(2, '<div class="sh"><b>서류 정보</b><span class="sp"></span><span class="btn">원본 보기</span>' + b('반려','',5) + '</div>' + kv(*doc)) + f'<div><div class="lb">판매자</div>{search("판매자E", "1", None, 3, 4, 236, CAND[4:5]) if done else search("판매자V", "1", 0, 3, 4, 236, CAND[:1])}</div>'
    ft = f'<span class="sub">지정 {1 if done else 0}건</span><span class="sp"></span>' + b('닫기') + b('저장','p' if done else 'off',6)
    return lst('서류확인', KEYS['서류확인'], note=True, over=plain(over, pop('판매자 지정', f'<div style="display:grid;grid-template-columns:484px 1fr;gap:24px"><div>{left}</div><div style="display:grid;gap:16px;align-content:start">{right}</div></div>', ft, BIG)) + over)
AN = lambda: [A(1,'미확인 서류','유캔싸인, 메일로 접수됐으나 판매자를 찾지 못한 서류. 클릭 시 오른쪽에 정보 표시','처리완료: 지정, 반려한 서류와 처리자, 처리일시, 사유'),
  A(2,'서류 정보','AI가 읽은 값. 원본 보기 클릭 시 새 창'),
  A(3,'판매자 검색','서류의 상호명으로 자동 검색됨. 다시 검색 가능'),
  CS(4,'검색 결과',[('지정 전',None),('1건 지정 후','assign2')],'선택 시 왼쪽 목록에 바로 표시. 저장 전까지 변경 가능','모달을 닫지 않고 다음 서류 이어서 지정'),
  A(5,'버튼 - 반려',go('맞는 판매자가 없는 서류 종료','sl-assign','asgrej')),
  A(6,'버튼 - 저장','지정한 서류 일괄 저장. 모달 유지, 저장한 서류는 처리완료로 이동','저장 시 서류확인으로 이동, AI 서류 검사 시작')]
sh_asg = sheet('sl-assign','판매자 지정','판매자 지정','판매자통합관리 > 판매자미확인 > 판매자 지정','user-plus',[
 SCR('assign','미확인', assign(0), *AN()), SCR('assign2','이어서 지정', assign(1), of='assign'),
 SCR('asgfin','처리완료', asgdone(),
  A(1,'처리완료 목록','최신순 표시. 자동 지정한 서류의 처리자는 시스템'),
  A(2,'서류 정보','선택한 서류의 정보와 원본 확인')),
 SCR('asgrej','반려', assign(0, pop('서류 반려', rj(['가입하지 않은 판매자','중복 접수','계약 서류가 아님','기타'],(1,2),'우편으로 접수함'), b('취소') + b('반려','p',3))),
  A(1,'사유','1개 선택, 필수'),A(2,'기타 직접 입력','기타 선택 시 표시. 1~100자, 필수'),
  A(3,'버튼 - 반려','처리완료로 이동. 원본, 사유, 처리자, 처리일시 보관. 되돌리기 불가'), modal=True)],
 policyHtml='notes/policy-assign.html', questions=[Q('반려한 서류 보관','개인정보가 있어 **보관 기간** 결정 필요'),Q('반려 사유 목록','선택 항목은 **예시**임. 운영팀과 결정 필요')])
# ═════════ 2. 판매자상세
okt = lambda ok, why='': '<span class="g" style="gap:6px">' + c(ok, 'k' if ok==OK else 'x') + (f'<span>{why}</span>' if why else '') + '</span>'  # 정산여부: 태그 옆에 사유
def info(k):
    r = D[k]; fin = r['ok']==OK
    return sec('판매자 정보','',kv(('판매자명',r['n']),('아이디',r['id']),('전화번호',r['ftel']),('이메일',r['fem']),('가입일',r['joined']),('최근 접속일시','2026-12-28 09:14'),k3=True),1) \
     + sec('사업자 정보','',kv(('상호명',r['n']+' 상사'),('대표자명',r['frep']),('사업자등록번호',r['no']),('사업자 구분','사업자(개인)'),('업태/업종','도소매/의류'),('대표자 연락처',r['ftel']),('홈페이지','sample.com'),('주소',r['addr']+' 100'),k3=True),2) \
     + sec('결제 정보','<span class="btn">결제·정산 보기</span>',kv(('30일 매출',r['sale']),('건당 최대 결제','220,000원' if r['sale'] else ''),('결제 사용','사용'),k3=True),3) \
     + sec('정산 정보','',kv(('정산여부',okt(r['ok'],r['okwhy'])),('정산일','D+5'),('정산 은행',f'샘플은행 {r["acct"]}'),k3=True),4)
d_info = sheet('sd-info','기본정보','기본정보','판매자통합관리 > 판매자 > 기본정보','user-plus',[SCR('d-info','기본', det('B','기본정보',info('B'),m={'sum':5,'nav':6}),
  A(1,'판매자 정보','가입할 때 입력한 정보. 상세에서는 가림 없이 표시'),A(2,'사업자 정보','사업자 구분: 사업자(법인) / 사업자(개인) / 개인판매자','개인판매자는 사업자등록번호 하이픈(-)'),
  A(3,'결제 정보',go('주요 값만 표시. 버튼 - 결제·정산 보기: 결제·정산 탭으로 이동','sd-pay')),A(4,'정산 정보','정산불가면 사유 함께 표시'),
  A(5,'현재 상태','모든 탭에서 같은 위치에 고정. 사유가 길면 말줄임, 마우스 올리면 전체 표시'),A(6,'이전 / 다음','목록의 검색 결과 순서대로 이동'))], policyHtml='notes/policy-detail.html', questions=[Q('판매자명, 상호명','ERP에는 상호 하나만 있음. 페이앱이 **두 값을 따로 주는지** 확인 필요')])
# 계약·서류: 왼쪽 원본, 오른쪽 발송이력 → 제출서류 → 대조 결과, 처리 버튼은 하단에 모은다
HS = ['방법','받는 곳','결과','처리자','발송일시']; HF = ['서류','제출 횟수','접수 경로','검사결과','접수일시']; HC = ['항목','계약서','첨부 서류','가입 정보','결과','확인']
DA = ['계약서 재발송','서류 재요청','서류 수동등록','검토완료']; G = c('일치','k')
def paper(t, *l, hl=None): return f'<div><b>{t}</b>' + ''.join(f'<p{" class=hl" if i==hl else ""}>{x}</p>' for i, x in enumerate(l)) + '</div>'
NP = '<span style="color:var(--body)">데이터가 없습니다.</span>'
def docs(k, send, files, on, pp, cmp, act, m=None, over=''):
    m = m or {}
    left = sec('원본', '<span class="btn">확대</span><span class="btn">회전</span><span class="btn">내려받기</span>' if files else '', f'<div class="paper">{pp}</div>', m.get('paper'))
    right = sec('계약서 발송이력','',box(HS, send),m.get('send')) + sec('제출서류','',box(HF, files, on=on),m.get('file')) + sec('대조 결과','',box(HC, cmp),m.get('cmp'))
    return det(k, '계약·서류', f'<div class="l">{left}</div><div class="r2">{right}</div>', over, m, acts(DA, act), 'dd')
def cmps(k, bad=None, why='', a=None, done=False):
    r = D[k]; vals = [('은행','샘플은행'),('계좌번호',r['acct']),('예금주',r['n']),('상호명',r['n']+' 상사'),('대표자명',r['frep']),('사업자등록번호',r['no'])]
    return [(t, v, (a or '') if t==bad else v, v, (c('확인완료','k') if done else c(why,'o')) if t==bad else G, f'<span class="btn sm">{"확인취소" if done else "직접확인"}</span>' if t==bad else '') for t, v in sorted(vals, key=lambda x: x[0]!=bad)]
sd = lambda k, res='서명완료', when='2026-12-18 14:02': [('이메일',D[k]['fem'],res,'시스템',when)]
fs = lambda st, when='2026-12-23 10:20', no='1회': [(t,no,'유캔싸인',x,when) for t, x in zip(('계약서','사업자등록증','신분증','통장 사본'), st)]
bank = lambda k, name, hl=2: paper('통장 사본','은행 샘플은행',f'계좌번호 {D[k]["acct"]}',f'예금주 {name}',hl=hl)
s3 = [('이메일','s19@sample.com','기간만료','담당자B','2026-12-18 09:20'),('이메일','s19@sample.com','기간만료','시스템','2026-12-04 14:02')]
docV = lambda m=None, over='': docs('V', s3, [], None, NP, [], DA[:1]+DA[2:3], m, over)
docA = lambda m=None, over='': docs('A', sd('A'), fs((G,G,G,c('판독불가','o'))), 3, bank('A','판▒자A'), cmps('A','예금주','판독불가'), DA[:3], m, over)
again = fs((G,G,G))[:3] + [('통장 사본','2회 ▴','판매자 제출',c('정보불일치','o'),'2026-12-28 11:32'),('<span class="sub" style="padding-left:12px">└ 이전 파일</span>','<span class="sub">1회</span>','<span class="sub">유캔싸인</span>','<span class="sub">판독불가</span>','<span class="sub">2026-12-23 10:20</span>')]
rq = '<div class="opt">' + ''.join(f'<div style="{"display:block;padding:8px 12px" if t=="추가 서류" else ""}"><div class="g" style="width:100%"><span class="ck{" y" if on else ""}">{"✓" if on else ""}</span>{t}<span class="sp"></span>{f"<span class=btn style=min-width:200px;justify-content:space-between>{w}<span>▾</span></span>" if on else ""}</div>{f"<div class=inp style=width:100%;margin-top:8px>{x}</div>" if x else ""}</div>' for t, on, w, x in [('사업자등록증',0,'',''),('신분증',1,'뒷자리 가림 필요',''),('통장 사본',1,'예금주 확인 불가',''),('추가 서류',1,'기타(직접 입력)','통신판매업 신고증이 필요합니다.')]) + '</div>'
P_req = pop('서류 재요청', M(1, '<div class="lb">다시 받을 서류</div>'+rq) + M(2, '<div class="lb">보내는 방법</div><div class="g" style="gap:20px"><span class="g"><span class="ck y">✓</span>알림톡 010-0000-0001</span><span class="g"><span class="ck y">✓</span>이메일 s01@sample.com</span></div>'), b('취소') + b('요청','p',3))
P_snd = pop('계약서 재발송', M(1, '<div class="lb">이메일</div><span class="inp f" style="width:100%">s19@sample.com</span>') + M(2, '<div class="lb">서명 유효기간</div><span class="inp" style="width:100%">14일<span class="sp"></span>▾</span>') + M(3, '<div class="g"><span class="ck y">✓</span>알림톡 함께 보내기 010-0000-0019</div>'), b('취소') + b('재발송','p',4))
d_doc = sheet('sd-doc','계약·서류','계약·서류','판매자통합관리 > 판매자 > 계약·서류','doc-check',[
 SCR('doc-sign','서명대기·회신대기', docs('W', sd('W','미서명','2026-12-27 17:20'), [], None, NP, [], DA[:1]+DA[2:3], {'send':1,'file':2}),
  A(1,'계약서 발송이력','서명, 서류 제출 완료 시 서명완료로 변경, 서류확인으로 이동'),
  A(2,'제출서류','접수한 서류 없음: “데이터가 없습니다.”')),
 SCR('doc-fail','서명대기·검토필요', docV({'send':1,'act':2}),
  A(1,'계약서 발송이력','서명기간만료: 유캔싸인 서명 유효기간이 끝남','발송실패: 이메일 오류로 발송되지 않음'),
  A(2,'처리 버튼',go('버튼 - 계약서 재발송: 이메일 확인 후 재발송','sd-doc','resend'),go('버튼 - 서류 수동등록: 우편, 메일로 받은 계약서 등록','sl-register'))),
 SCR('doc-auto','서류확인·자동처리중', docs('M', sd('M','서명완료','2026-12-27 16:40'), fs(('검사중',)*4,'2026-12-28 11:50'), 0, paper('계약서','상호 판매자M 상사',f'대표자 {D["M"]["frep"]}',f'등록번호 {D["M"]["no"]}'), [], (), {'file':1,'act':2}),
  A(1,'제출서류','AI 검사 중에는 검사중 표시. 통과 시 업종심사로 자동 이동'),A(2,'처리 버튼','검사 중 비활성')),
 SCR('d-doc','서류확인·검토필요', docA({'paper':1,'send':2,'file':3,'cmp':4,'act':5}),
  A(1,'원본','제출서류에서 선택한 파일 표시. 확인이 필요한 첫 파일이 기본','AI가 읽지 못했거나 값이 다른 위치 강조'),
  A(2,'계약서 발송이력','자동 발송, 재발송 이력 모두 표시'),
  CS(3,'제출서류',[('최초 제출',None),('재제출','again')],'서류별 최근 파일 1건만 표시. 클릭 시 왼쪽 원본 변경','다시 받으면 같은 줄의 파일 교체. 제출 횟수 클릭 시 이전 파일 펼침'),
  CS(4,'대조 결과',[('직접확인 전',None),('직접확인 후','doc-checked')],'계약서, 첨부 서류, 가입 정보 비교. 확인할 항목을 맨 위에 표시, AI가 읽지 못한 값은 하이픈(-)','버튼 - 직접확인: 원본에 문제가 없을 때 사용. 확인완료로 변경, 버튼은 확인취소로 변경'),
  A(5,'처리 버튼',go('버튼 - 계약서 재발송: 계약서 작성 오류 시 다시 서명받음','sd-doc','resend'),go('버튼 - 서류 재요청: 잘못된 첨부 파일만 다시 받음','sd-doc','request'),go('버튼 - 서류 수동등록: 우편, 메일로 받은 파일을 담당자가 등록','sl-register'),'버튼 - 검토완료: 모든 항목이 일치 또는 확인완료일 때 활성. 업종심사로 이동')),
 SCR('doc-checked','직접확인 후', docs('A', sd('A'), fs((G,G,G,c('확인완료','k'))), 3, bank('A','판▒자A'), cmps('A','예금주','판독불가',done=True), DA, {'cmp':4,'act':5}), of='d-doc'),
 SCR('doc-wait','서류확인·회신대기', docs('N', sd('N'), fs((G,G,G,c('재요청','v'))), 3, bank('N',D['N']['frep']), cmps('N','예금주','정보불일치',D['N']['frep']), DA[:3], {'file':1,'act':2}),
  A(1,'재요청','판매자에게 다시 요청한 파일. 제출 시 새 파일로 교체'),
  A(2,'처리 버튼','미제출 시 서류 재요청 다시 발송 또는 서류 수동등록')),
 SCR('again','재제출', docs('N2', sd('N2'), again, 3, bank('N2',D['N2']['frep']), cmps('N2','예금주','정보불일치',D['N2']['frep']), DA[:3], {'file':3,'cmp':4}), of='d-doc'),
 SCR('doc-after','업종심사 이후', docs('D', sd('D','서명완료','2025-11-28 14:02'), fs((G,)*4,'2025-11-29 10:20'), 0, paper('계약서','상호 판매자D 상사',f'대표자 {D["D"]["frep"]}',f'등록번호 {D["D"]["no"]}'), cmps('D'), DA[:3], {'act':1}),
  A(1,'처리 버튼','서류 오류를 뒤늦게 발견한 경우 진행단계 유지, 파일만 교체. 검토완료 비활성')),
 SCR('resend','계약서 재발송', docV(None, P_snd),
  A(1,'이메일','수정 시 판매자 정보에도 반영'),A(2,'서명 유효기간','기본 14일. 서명기간만료는 기존 계약서의 기간만 연장해 재발송'),A(3,'알림톡 함께 보내기','선택 시 알림톡도 발송'),
  A(4,'버튼 - 재발송','회신대기(서명대기)로 변경. 이전 계약서는 이력에 보관'), modal=True),
 SCR('request','서류 재요청', docA(None, P_req),
  A(1,'다시 받을 서류','1개 이상 선택, 파일별 사유 선택. AI가 찾은 사유가 기본값','기타(직접 입력): 1~100자. 판매자에게 그대로 표시됨'),
  A(2,'보내는 방법',go('알림톡, 이메일로 서류 제출 링크 발송','sf-send')),
  A(3,'버튼 - 요청','회신대기(서류재요청)로 변경'), modal=True)],
 policyHtml='notes/policy-doc.html',
 questions=[*PQ('mail'),Q('서명 재촉','재촉 주기, 횟수는 설정 화면 기획 시 결정')])
# 업종심사
BA = ['재심사','거절','업종증빙 요청','보증보험 신청','승인']; NB = ('',)*7
# 회원가입 화면에서 받는 값: 예상 월매출 금액, 상품/서비스 설명
GOODS = {'C': ('300만원','여성 의류 판매, 주문서로 결제'), 'F': ('200만원','온라인 강의, 매월 정기결제'), 'R': ('400만원','생활용품 판매, 주문서로 결제')}
def bizb(k, ai, src, res=('',)*4, m=None, ev=()):
    m = m or {}
    return sec('가입 정보','',kv(('홈페이지','https://sample-shop.example'),('건당 거래 금액','50만원 이하'),('예상 월매출 금액',GOODS.get(k,GOODS['C'])[0]),('상품/서비스 설명',GOODS.get(k,GOODS['C'])[1])),m.get('join')) + sec('AI 업종조사','',kv(*zip(('판매 업종','상거래 형태','판매 채널','업력','AI 판단','조사일시'), ai[:6]))+'<div style="margin-top:-1px">'+kv(('조사 의견',ai[6]),one=True)+'</div>',m.get('ai')) + sec('AI 참고링크','',box(['구분','내용','열기','확인일시'], [(a,t,"<span class='btn sm'>열기</span>",w) for a,t,w in src]),m.get('src')) + sec('업종증빙 자료','',box(['구분','내용','열기','접수일시'], [(a,t,"<span class='btn sm'>열기</span>" if o else '',w) for a,t,o,w in ev]),m.get('ev')) + sec('심사결과','',kv(*zip(('결과','사유','처리자','처리일시'), res)), m.get('res'))
SR = [('홈페이지','https://sample-shop.example','2026-12-27 14:08'),('인스타그램','최근 게시물 2026-12-24','2026-12-27 14:09')]
AF = ('온라인 콘텐츠','무형 상품, 정기결제','홈페이지, 인스타그램','약 1년 6개월',c(RV,'o'),'2026-12-27 14:10','강의 콘텐츠를 월 정기결제로 판매합니다. 환불 기준이 홈페이지에 없어 확인이 필요합니다.')
AC = ('의류','실물 상품','홈페이지, 인스타그램','약 2년',c(AP,'k'),'2026-12-27 14:10','여성 의류를 판매하는 쇼핑몰입니다. 사업자 정보가 가입 정보와 같고 위험 요소를 찾지 못했습니다.')
biz = lambda k, on, ai, src, res=('',)*4, m=None, over='', ev=(): det(k,'업종심사',bizb(k,ai,src,res,m,ev),over,m,acts(BA,on))
RJ = ['취급 제한 업종','서류 허위·위조','판매자 포기','보증보험 가입 불가','기타']
P_ins = lambda k, amt='50,000,000', kind='신규': pop('보증보험 신청', M(1, '<div class="lb">신청 구분</div>' + radio(['신규','증액','갱신'], kind)) + '<div style="height:16px"></div>' + f'<div class="two">{M(2, f"<div class=lb>보증금액</div><span class=inp style=width:100%>{amt}<span class=sp></span>원</span>")}{M(3, "<div class=lb>보증기간</div><span class=inp style=width:100%>2년<span class=sp></span>▾</span>")}</div>', b('취소') + b('신청','p',4))
INSA = [A(1,'신청 구분','보증보험상태에 맞춰 자동 선택, 변경 가능','가입필요: 신규 / 증액필요: 증액 / 만료예정, 기간만료: 갱신'),A(2,'보증금액','판매자와 통화해 정한 금액, 필수'),A(3,'보증기간','1년 / 2년 / 3년 / 4년, 필수')]
d_biz = sheet('sd-biz','업종심사','업종심사','판매자통합관리 > 판매자 > 업종심사','shield',[
 SCR('biz-before','업종심사 이전', biz('A',(),NB,[],m={'join':1,'ai':2,'act':3}),A(1,'가입 정보','가입할 때 입력한 값. AI 업종조사에 사용'),A(2,'AI 업종조사','서명대기, 서류확인 단계는 하이픈(-)'),A(3,'처리 버튼','모두 비활성')),
 SCR('biz-auto','업종심사·자동처리중', biz('L',(),NB,[],m={'ai':1,'act':2}),
  A(1,'AI 업종조사','서류확인이 끝나면 자동 시작. 조사 중 하이픈(-), 완료 시 검토필요 또는 승인대기로 변경'),A(2,'처리 버튼','조사 중 비활성')),
 SCR('d-biz','업종심사·검토필요', biz('F',BA[1:],AF,SR,m={'ai':1,'src':2,'ev':3,'act':4}),
  A(1,'AI 업종조사','AI가 확인이 필요하다고 판단함. 담당자가 판매자와 통화 후 결정'),A(2,'AI 참고링크','AI 판단에 사용한 링크, 최대 5건. 열기 클릭 시 새 창'),CS(3,'업종증빙 자료',[('제출 전',None),('제출 후','biz-evd')],'판매자가 제출한 자료. 열기 클릭 시 새 창','여러 번 요청하면 최신순 추가'),
  A(4,'처리 버튼','버튼 - 재심사: 거절한 판매자만 활성',go('버튼 - 거절: 심사완료, 정산불가로 변경','sd-biz','reject'),go('버튼 - 업종증빙 요청: 업종 확인 자료 요청','sd-biz','biz-ev'),go('버튼 - 보증보험 신청: 보증보험 필요 여부는 담당자가 결정','sd-biz','biz-ins'),'버튼 - 승인: 심사완료, 정산가능으로 변경')),
 SCR('biz-evd','제출 후', biz('F',BA[1:],AF,SR,m={'ai':1,'src':2,'ev':3,'act':4},ev=[('판매 페이지 주소','https://sample-shop.example/store',1,'2026-12-28 11:20'),('매장 사진','매장사진_1.jpg',1,'2026-12-28 11:20')]), of='d-biz'),
 SCR('biz-wait','업종심사·회신대기', biz('I',BA[1:],AF[:4]+(c(RV,'o'),'2026-12-27 14:10','홈페이지에 등록된 상품이 없어 판매 업종을 확인하지 못했습니다.'),SR[1:],m={'ev':1,'act':2},ev=[('매장 사진','요청함',0,''),('판매 페이지 주소','요청함',0,'')]),
  A(1,'업종증빙 자료',go('요청한 자료 표시. 제출 시 파일, 주소로 바뀌고 검토필요(업종확인)로 변경','sf-submit')),
  A(2,'처리 버튼','자료 제출 전에도 거절, 보증보험 신청, 승인 가능')),
 SCR('biz-ok','업종심사·승인대기', biz('C',BA[1:],AC,SR,m={'ai':1,'act':2}),
  A(1,'AI 업종조사','AI가 문제를 찾지 못함'),A(2,'처리 버튼','승인 클릭 시 완료. 목록의 선택승인과 같음','AI 판단과 다르면 거절 또는 보증보험 신청')),
 SCR('biz-ins2','보증보험', biz('J',(),AF,SR,('보증보험 신청','5,000만 원, 2년','담당자A','2026-12-28 10:05'),m={'res':1,'act':2}),
  A(1,'심사결과',go('담당자가 신청한 보증금액, 보증기간','sd-ins','d-ins')),A(2,'처리 버튼','보증보험 진행 중 비활성')),
 SCR('biz-done','심사완료', biz('R',BA[:1],AF[:4]+(c(RV,'o'),'2026-12-21 14:10','취급이 제한된 상품을 판매하는 것으로 확인했습니다.'),[(a,t.replace('12-24','12-19'),w.replace('12-27','12-21')) for a,t,w in SR],('거절','취급 제한 업종','담당자A','2026-12-22 11:15'),m={'res':1,'act':2}),
  A(1,'심사결과','처리 결과와 사유 표시'),A(2,'버튼 - 재심사','거절한 판매자만 활성. 클릭 시 업종심사로 돌아가고 AI 업종조사 재실행','완료 시 승인대기 또는 검토필요로 변경. 이전 결과는 자동이력에 보관')),
 SCR('reject','심사 거절', biz('F',BA[1:],AF,SR,over=pop('심사 거절', rj(RJ,(1,2),'운영 중단 예정'), b('취소') + b('거절','p',3))),
  A(1,'사유','1개 선택, 필수'),A(2,'기타 직접 입력','기타 선택 시 표시. 1~100자, 필수'),A(3,'버튼 - 거절','심사완료, 정산불가(심사거절)로 변경. 판매자에게 사유 발송 안 함'), modal=True),
 SCR('biz-ev','업종증빙 요청', biz('F',BA[1:],AF,SR,over=pop('업종증빙 요청', M(1, '<div class="lb">요청할 자료</div>' + opt(['명함','매장 사진','판매 페이지 주소 (홈페이지, 블로그, SNS)','기타(직접 입력)'],[1,2],'ck')) + M(2, '<div class="lb">보내는 방법</div><div class="g" style="gap:20px"><span class="g"><span class="ck y">✓</span>알림톡 010-0000-0006</span><span class="g"><span class="ck y">✓</span>이메일 s06@sample.com</span></div>'), b('취소') + b('요청','p',3))),
  A(1,'요청할 자료','1개 이상 선택. 기타 선택 시 1~100자 입력'),A(2,'보내는 방법',go('알림톡, 이메일로 서류 제출 링크 발송','sf-send')),A(3,'버튼 - 요청','회신대기(업종증빙요청)로 변경'), modal=True),
 SCR('biz-ins','보증보험 신청', biz('F',BA[1:],AF,SR,over=P_ins('F')), *INSA, A(4,'버튼 - 신청',go('보증보험 단계, 회신대기(동의대기)로 변경. 판매자에게 동의 안내 자동 발송','sf-agree'),'법인: 동의 없이 SGI에 바로 신청, 자동처리중(SGI심사중)으로 변경'), modal=True)],
 policyHtml='notes/policy-biz.html',
 questions=[*PQ('ok'),Q('거절 사유 목록','선택 항목은 **예시**임. 운영팀과 결정 필요'),Q('처리 권한','승인, 거절, 정산 변경을 **모든 담당자**에게 열지, 업무별로 나눌지 결정 필요')])
# 보증보험
IA = ['거절','미갱신 처리','동의완료 처리','증권등록처리','보증보험 신청']
def insb(k, cur, prog, old, on=(), m=None, over=''):
    m = m or {}
    return det(k,'보증보험', sec('보증보험','',kv(*zip(('보증보험상태','신청 구분','보증금액','보증기간','만료일','신청 사유'), cur)),m.get('cur')) + sec('진행이력','',box(['구분','내용','처리자','일시'], prog),m.get('prog')) + sec('이전 보증보험','',box(['보증금액','보증기간','만료일','종료 사유','처리자','일시'], old),m.get('old')), over, m, acts(IA,on))
pH = [('기준초과','최근 30일 매출 7,200,000원','시스템','2026-12-26 00:10')]
insH = lambda m=None, over='': insb('H',(c('가입필요','o'),'','','','',''),pH,[],IA[4:],m,over)
insG = lambda m=None, over='': insb('G',(c('증액필요','o'),'신규','1,000만 원','1년','2027-08-30','업종심사'),[('한도초과','최근 30일 매출 14,200,000원','시스템','2026-12-27 00:10'),('증권등록처리','정산가능으로 변경','담당자C','2026-08-31 10:20')],[],IA[4:],m,over)
cP = [('가입 확인','1,000만 원, 1년','시스템','2025-12-20 11:00')]
insP = lambda m=None, over='': insb('P',(c('기간만료','red'),'신규','1,000만 원','1년','2026-12-20','업종심사'), [('기간만료','보증보험 기간이 끝났습니다.','시스템','2026-12-20 00:00')]+cP, [], (IA[1],IA[4]), m, over)
p1 = ('보증보험 신청','5,000만 원, 2년','담당자A','2026-12-28 10:05'); p2 = ('동의 안내','알림톡 발송','시스템','2026-12-28 10:05')
insJ = lambda m=None, over='': insb('J',(c('가입필요','o'),'신규','5,000만 원','2년','','업종심사'),[p2,p1],[],(IA[0],IA[2]),m,over)
q = [('신청서 발송','SGI에 메일 발송','시스템','2026-12-24 11:02'),('동의완료','판매자가 동의완료를 눌렀습니다.','판매자','2026-12-24 11:01'),('동의 안내','알림톡 발송','시스템','2026-12-23 15:30'),('보증보험 신청','3,000만 원, 1년','담당자A','2026-12-23 15:30')]
insZ = lambda m=None, over='': insb('Z',(c('가입필요','o'),'신규','2,000만 원','1년','','업종심사'),[('SGI 회신','보완 요청: 개인정보 동의 확인 불가','SGI','2026-12-27 16:20'),('신청서 발송','SGI에 메일 발송','시스템','2026-12-27 10:12'),('동의완료','전화로 확인','담당자A','2026-12-27 10:12')],[],(IA[0],IA[4]),m,over)
insO = lambda m=None, over='': insb('O',(c('가입완료','k'),'신규','2,000만 원','2년','2028-12-27','업종심사'),[('가입 확인','증권등록대기로 변경','시스템','2026-12-28 09:10'),('신청서 발송','SGI에 메일 발송','시스템','2026-12-26 14:02'),('동의완료','판매자가 동의완료를 눌렀습니다.','판매자','2026-12-26 14:01')],[],(IA[3],),m,over)
d_ins = sheet('sd-ins','보증보험','보증보험','판매자통합관리 > 판매자 > 보증보험','shield',[
 SCR('d-insnone','해당 없음', insb('A',('',)*6,[],[],(),{'cur':1}),A(1,'보증보험','보증보험이 필요 없거나 업종심사 전이면 하이픈(-)')),
 SCR('d-ins','보증보험·회신대기', insJ({'cur':1,'prog':2,'old':3,'act':4}),
  A(1,'보증보험','업종심사에서 정한 보증금액, 보증기간'),
  A(2,'진행이력',go('신청 시 SGI 동의 안내 자동 발송. 판매자가 알림톡의 동의완료를 누르면 다음 진행','sf-agree')),
  A(3,'이전 보증보험','갱신 또는 미갱신 처리한 보증보험'),
  A(4,'처리 버튼',go('버튼 - 거절: 판매자가 가입하지 않겠다고 한 경우','sd-ins','ins-rej'),go('버튼 - 동의완료 처리: 판매자가 전화로 동의를 알린 경우 담당자가 대신 처리','sd-ins','agree-al'))),
 SCR('ins-sgi','보증보험·자동처리중', insb('Y',(c('가입필요','o'),'신규','3,000만 원','1년','','업종심사'),q,[],(),{'prog':1,'act':2}),
  A(1,'진행이력','동의완료 시 SGI에 신청서 자동 발송, 가입 여부 주기적 조회. 전자서명, 보험료 납부는 SGI가 직접 안내'),A(2,'처리 버튼','SGI 결과 전까지 비활성')),
 SCR('ins-err','보증보험·검토필요', insZ({'prog':1,'act':2}),
  A(1,'SGI 회신','SGI 보완 요청 또는 거절 내용 표시'),A(2,'처리 버튼',go('버튼 - 거절: SGI가 거절했거나 판매자가 가입하지 않는 경우','sd-ins','ins-rej'),go('버튼 - 보증보험 신청: 판매자 확인 후 재신청. 동의 안내부터 다시 진행','sd-ins','insreq'))),
 SCR('ins-cert','보증보험·증권등록대기', insO({'cur':1,'prog':2,'act':3}),
  A(1,'보증보험','SGI 가입이 확인되면 보증보험상태는 가입완료, 정산여부는 정산불가 유지'),
  A(2,'진행이력','SGI 가입 확인 시 검토필요(증권등록대기)로 자동 변경'),
  A(3,'버튼 - 증권등록처리',go('심사완료, 정산가능으로 변경','sd-ins','cert-al'))),
 SCR('ins-on','심사완료·가입완료', insb('D',(c('가입완료','k'),'신규','3,000만 원','2년','2027-11-30','업종심사'),[('증권등록처리','심사완료, 정산가능으로 변경','담당자A','2025-11-30 14:20'),('가입 확인','증권등록대기로 변경','시스템','2025-11-30 11:00'),('신청서 발송','SGI에 메일 발송','시스템','2025-11-28 15:30'),('동의완료','판매자가 동의완료를 눌렀습니다.','판매자','2025-11-28 15:29')],[],IA[4:],{'prog':1,'act':2}),
  A(1,'진행이력','증권등록처리 시 심사완료, 정산가능으로 변경'),A(2,'처리 버튼','증액이 필요하면 보증보험 신청')),
 SCR('ins-need','심사완료·검토필요', insH({'cur':1,'prog':2,'act':3}),
  CS(1,'보증보험',[('기준초과',None),('한도초과','ins-over'),('만료예정','ins-soon'),('기간만료','expired')],'기준초과: 보증보험 없이 건당 50만원 또는 월 매출 500만원 초과. 가입필요로 표시','한도초과: 매출이 가입한 보증금액을 넘음. 증액필요로 표시','만료예정: 만료 3개월 전부터','기간만료: 보증보험 기간이 끝남'),
  A(2,'진행이력','기준 초과, 만료 일시 표시'),
  A(3,'처리 버튼',go('갱신하지 않으면 미갱신 처리','sd-ins','norenew'),go('판매자와 통화 후 필요하면 보증보험 신청(증액, 갱신 같음)','sd-ins','insreq'),go('정산을 막아야 하면 결제·정산에서 정산 변경','sd-pay','settle'))),
 SCR('ins-over','한도초과', insG({'cur':1,'prog':2,'act':3}), of='ins-need'),
 SCR('ins-soon','만료예정', insb('B',(c('만료예정','o'),'신규','1,000만 원','1년','2027-01-20','업종심사'),[('만료예정','만료 3개월 전입니다.','시스템','2026-10-20 00:00'),('가입 확인','1,000만 원, 1년','시스템','2026-01-20 11:00')],[],(IA[1],IA[4]),{'cur':1,'prog':2,'act':3}), of='ins-need'),
 SCR('expired','기간만료', insP({'cur':1,'prog':2,'act':3}), of='ins-need'),
 SCR('ins-rej','심사 거절', insZ(None,pop('심사 거절', M(1, '<div class="lb">사유</div>' + opt(RJ,[3])), b('취소') + b('거절','p',2))),
  A(1,'사유','업종심사의 심사 거절과 같음','판매자 포기: 판매자가 가입하지 않겠다고 함','보증보험 가입 불가: SGI가 가입을 거절함'),A(2,'버튼 - 거절',go('심사완료, 정산불가(심사거절)로 변경. 다시 진행하려면 업종심사에서 재심사','sd-biz','biz-done')), modal=True),
 SCR('insreq','보증보험 신청', insG(None,P_ins('G','20,000,000','증액')), *INSA, A(4,'버튼 - 신청',go('회신대기(동의대기)로 변경, 동의 안내 자동 발송. 진행단계는 심사완료 유지','sf-agree'),'법인: 동의 없이 SGI에 바로 신청, 자동처리중(SGI심사중)으로 변경'), modal=True),
 SCR('norenew','미갱신 처리', insP(None,alert('보증보험을 갱신하지 않고<br>종료하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='보증보험을 갱신하지 않고 종료하시겠습니까?')),A(2,'버튼 - 확인','보증보험 업무만 종료, 보증보험 탭에서 숨김. 정산여부 변경 없음','이전 보증보험에 처리자, 일시 보관. 이후 기준을 넘으면 기준초과로 다시 표시'), alarm=True),
 SCR('agree-al','동의완료 처리', insJ(None,alert('판매자의 SGI 동의를<br>확인하셨습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='판매자의 SGI 동의를 확인하셨습니까?')),A(2,'버튼 - 확인','SGI에 신청서 발송, 자동처리중(SGI심사중)으로 변경. 담당자, 일시 보관'), alarm=True),
 SCR('cert-al','증권등록처리', insO(None,alert('증권등록처리를<br>하시겠습니까?')),
  A(1,'문구',dict(t='안내 문구 ',copy='증권등록처리를 하시겠습니까?')),A(2,'버튼 - 확인','심사완료, 정산가능으로 변경. 담당자, 일시 보관','증액, 갱신은 진행단계 심사완료 유지, 증권등록대기만 해제'), alarm=True)],
 policyHtml='notes/policy-ins.html',
 questions=[*PQ('cert','over'),Q('SGI 신청서 자동 발송','동의완료 후 SGI 신청서 **자동 발송 가능 여부** 팬톡 개발 확인 필요')])
# 결제·정산
FEE = [('신용카드','사용'),('법인카드','불가'),('카드리더',''),('휴대전화(직계약)','안함'),('휴대전화(실물)','안함'),('휴대전화(디지털)','안함'),('등록결제',''),('계좌이체','사용'),('가상계좌','안함'),('네이버페이','사용'),('카카오페이','불가'),('스마일페이','사용'),('위챗페이',''),('애플페이','사용'),('페이코','사용'),('내통장결제','사용'),('토스페이','사용'),('해외카드','')]
def fee(l): return box(['결제수단','사용여부','수수료','정산일'], [(t,u,"0원" if t=="가상계좌" else "0.00%","D+5" if t in ("신용카드","계좌이체","가상계좌") or "휴대" in t else "") for t,u in l])
def pay(m=None, over=''):
    m = m or {}
    return det('T','결제·정산', sec('정산','',kv(('정산여부',okt(NO,'기타: 판매자 요청으로 정산 보류')),('정산 은행',f'샘플은행 {D["T"]["acct"]} (예금주 판매자T)'),('처리자','담당자A'),('변경일시','2026-12-23 16:20')),m.get('set')) + sec('매출','',kv(('오늘','0원'),('이번 달','1,020,000원'),('30일 매출','1,120,000원'),('30일 결제건수','24건'),('건당 최대 결제','220,000원'),('조회일시','2026-12-28 09:00'),k3=True),m.get('sale')) + sec('결제수단별 수수료','',f'<div class="two">{fee(FEE[:9])}{fee(FEE[9:])}</div>',m.get('fee')) + sec('정산 변경이력','',box(['변경 전','변경 후','사유','처리자','일시'], [(OK,NO,"기타: 판매자 요청으로 정산 보류","담당자A","2026-12-23 16:20"),(NO,OK,"증권등록처리","담당자A","2026-05-02 11:00")]),m.get('his')), over, m, acts(['정산 변경'],['정산 변경']))
d_pay = sheet('sd-pay','결제·정산','결제·정산','판매자통합관리 > 판매자 > 결제·정산','bag',[
 SCR('d-pay','기본', pay({'set':1,'sale':2,'fee':3,'his':4,'act':5}),
  A(1,'정산','정산불가면 사유 함께 표시'),A(2,'매출','보증보험 기준 초과 여부 확인용. 조회일시 함께 표시'),
  A(3,'결제수단별 수수료','결제수단별 사용여부, 최종 수수료, 정산일. 조회만 가능','화면 수치는 예시임'),
  A(4,'정산 변경이력','시스템, 담당자 변경 이력 모두 표시'),A(5,'버튼 - 정산 변경',go('심사완료 판매자만 활성','sd-pay','settle'))),
 SCR('settle','정산 변경', pay(None,pop('정산 변경', M(1, '<div class="lb">정산여부</div>' + radio([OK,NO],NO)) + rj(['보증보험가입필요','보증보험기간만료','민원 확인','기타'],(2,3),'판매자 요청으로 정산 보류'), b('취소') + b('저장','p',4))),
  A(1,'정산여부','정산가능 선택 시 사유 숨김'),A(2,'사유','1개 선택, 필수'),A(3,'기타 직접 입력','기타 선택 시 표시. 1~100자, 필수. 목록에도 표시됨'),A(4,'버튼 - 저장','페이앱에 반영, 변경이력에 보관'), modal=True)],
 policyHtml='notes/policy-pay.html', questions=[*PQ('ok'),Q('정산불가 반영','거절, 정산불가 변경도 페이앱에 **자동 반영 가능한지** 확인 필요'),Q('수수료 데이터','페이앱 통합어드민 값임. 운영센터로 **받는 방법** 페이앱 개발 확인 필요'),Q('정산불가 사유 목록','선택 항목은 **예시**임. 운영팀과 결정 필요')])
memo = sec('메모','',M(1, '<div class="g" style="width:100%"><span class="btn">서류처리 ▾</span><span class="inp ph" style="flex:1">내용을 입력하세요.</span><span class="btn p">등록</span></div>') + '<div style="height:8px"></div>' + M(2, box(['구분','내용','처리자','일시'], [(c('주의','red'),'사업자 통장만 접수 가능','담당자A','2026-12-23 11:05'),('서류처리','통장 예금주 확인 중','담당자B','2026-12-28 09:42'),('안내','계약서 작성 방법 안내함','담당자A','2026-12-22 16:10')]))) + sec('자동이력','',M(3, box(['구분','내용','처리자','일시'], [('처리상태','검토필요(판독불가)','시스템','2026-12-23 10:21'),('접수','계약서 접수 (유캔싸인)','시스템','2026-12-23 10:20'),('안내','계약서 발송','시스템','2026-12-18 14:02'),('가입','가입','판매자','2026-12-18 14:01')])))
d_memo = sheet('sd-memo','메모·이력','메모·이력','판매자통합관리 > 판매자 > 메모·이력','book',[SCR('d-memo','기본', det('A','메모·이력',memo),
  A(1,'메모 작성','구분: 서류처리 / 보증보험 / 정보변경 / 안내 / 주의 / 처리진행중 / 민원 / 기타','판매자와 통화한 내용도 기록'),A(2,'메모 목록','최신순, 주의 메모는 맨 위. 본인 메모만 수정 가능'),A(3,'자동이력','단계 이동, 안내 발송, 정산 변경 자동 기록. 수정 불가'))])
# ═════════ 3. 판매자 파일제출
mob = lambda x: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="in2">{x}</div></div></div>'
def card(t, why, f): return f'<div class="card"><div><b>{t}</b><div style="color:var(--warning-deep)">{why}</div></div>' + (f'<div class="opt"><div>{f}<span class="sp"></span>✕</div></div>' if f else '<div class="g"><span class="btn">사진 찍기</span><span class="btn">파일 선택</span></div>') + '</div>'
res = lambda ic, k, t: f'<div class="fit"><div class="mo"><div class="mt">페이앱</div><div class="res"><span class="ic {k}">{ic}</span>{M(1, f"<h1>{t}</h1>")}{M(2, "팬톡 문의", "span", "btn w")}</div></div></div>'
# 판매자 안내 문구: 기존 SMS 템플릿(계약서류 보충안내, 업종심사1, 보증보험 연장2)의 말투와 내용을 따른다
CALL = '<div>▶ 전화문의 1800-3772</div>'
MSG = {'doc': ('계약서류 보충 안내', '<div>안녕하세요. 판매자A님 페이앱입니다.</div><div>보내주신 계약서류와 관련하여 보충이 필요합니다. 아래 서류를 다시 제출해 주시기 바랍니다.</div><div>· 신분증: 뒷자리 가림 필요<br>· 통장 사본: 예금주 확인 불가<br>· 추가 서류: 통신판매업 신고증이 필요합니다.</div>'),
 'ev': ('업종심사 자료 요청', '<div>안녕하세요. 판매자F님 페이앱입니다.</div><div>보내주신 서류의 심사가 완료되었습니다. 결제액 정산을 위해 판매업종의 심사가 추가로 필요합니다. 업종을 확인할 수 있는 아래 자료를 제출해 주시기 바랍니다.</div><div>· 매장 사진<br>· 판매 페이지 주소 (홈페이지, 블로그, SNS)</div>'),
 'ins': ('보증보험 동의 안내', '<div>안녕하세요. 판매자J님 페이앱입니다.</div><div>보증보험 가입을 위해 SGI서울보증에서 조회동의가 필요합니다.</div><div>· 보증금액: 5,000만 원<br>· 보증기간: 2년</div><div>1. 아래 버튼으로 SGI서울보증 접속<br>2. [보험계약체결용 필수동의]에서 개인용 또는 개인사업자용 선택<br>3. 모두 동의 후 인증<br>4. 동의를 마친 뒤 동의완료 누르기</div><div>이후 SGI서울보증의 안내에 따라 전자서명과 보험료 납부를 진행해 주세요. (1~2일 소요)<br>보증보험 가입이 완료되면 정산이 가능합니다.</div>')}
def talkm(k, *btn): return f'<div class="fit"><div class="talk"><div class="sub" style="margin-bottom:6px;color:var(--ink)">페이앱</div><div class="bub"><div class="bh">알림톡 도착</div>' + M(1, f'<b>[페이앱] {MSG[k][0]}</b>{MSG[k][1]}{CALL}', 'div', 'bt') + '<div style="height:12px"></div>'.join(M(i+2, t, 'div', 'bb') for i, t in enumerate(btn)) + '</div></div></div>'
def mailm(k): return f'<div class="fit"><div class="mail"><div class="mb"><div class="sub">보낸 사람: 페이앱 · 받는 사람: s01@sample.com</div>' + M(1, f'<h1 style="font-size:20px;line-height:28px">[페이앱] {MSG[k][0]}</h1><div style="display:grid;gap:12px;margin-top:12px">{MSG[k][1]}{CALL}</div>') + M(2, '서류 제출하기', 'div', 'big') + '</div></div></div>'
f_send = sheet('sf-send','안내 발송','서류 제출 안내','판매자 상세 > 서류 재요청, 업종증빙 요청 > 판매자에게 발송','bell',
 [SCR('mail','이메일', mailm('doc'),CS(1,'본문',[('서류 재요청',None),('업종증빙 요청','mail-ev')],'알림톡과 같은 내용'),A(2,'버튼 - 서류 제출하기',go('서류 제출 페이지 열림','sf-submit')),fit=960), SCR('mail-ev','업종증빙', mailm('ev'),fit=960,of='mail')],
 [SCR('talk','알림톡', talkm('doc','서류 제출하기'),CS(1,'본문',[('서류 재요청',None),('업종증빙 요청','talk-ev')],'담당자가 고른 서류와 사유 모두 표시'),A(2,'버튼 - 서류 제출하기',go('서류 제출 페이지 열림. 로그인 불필요','sf-submit')),fit=390), SCR('talk-ev','업종증빙', talkm('ev','서류 제출하기'),fit=390,of='talk')])
f_agr = sheet('sf-agree','보증보험 동의','보증보험 동의 안내','판매자 상세 > 보증보험 신청 > 판매자에게 발송','shield',None,[
 SCR('agr','알림톡', talkm('ins','SGI 동의하러 가기','동의완료'),A(1,'본문','보증보험 신청 시 자동 발송. 입력한 보증금액, 보증기간 표시'),A(2,'버튼 - SGI 동의하러 가기','SGI서울보증 조회동의 화면 열림','메뉴: 보험계약체결용 필수동의 > 개인용 또는 개인사업자용'),A(3,'버튼 - 동의완료','SGI 동의 후 클릭'),fit=390),
 SCR('agrok','동의완료', res('✓','','동의완료가 접수되었습니다.'),A(1,'문구',go('SGI에 신청서 자동 발송, 자동처리중(SGI심사중)으로 변경','sd-ins','ins-sgi')),A(2,'버튼 - 팬톡 문의','팬톡 상담 열림'),fit=390)],
 policyHtml='notes/policy-agree.html')
f_sub = sheet('sf-submit','서류 제출','서류 제출','알림톡·이메일 > 서류 제출하기','phone',None,[
 SCR('one','서류 제출', mob('<h1>서류를 다시 제출해 주세요</h1>' + M(1, card('통장 사본','예금주 확인 불가','통장사본_2.jpg')) + M(2, '제출', 'div', 'big')),CS(1,'요청 서류',[('단건 제출',None),('복수건 제출','many'),('업종증빙 제출','evid')],'요청한 서류와 사유 표시. 사진 촬영 또는 파일 선택','여러 건이면 서류별로 첨부'),A(2,'버튼 - 제출','요청한 서류를 모두 첨부해야 활성. 제출 시 자동처리중(AI서류검사), 업종증빙은 검토필요(업종확인)로 변경','실패 시 첨부한 파일 유지'),fit=390),
 SCR('many','복수건 제출', mob('<h1>서류를 다시 제출해 주세요</h1>' + M(1, card('신분증','뒷자리 가림 필요','신분증.jpg') + '<div style="height:12px"></div>' + card('통장 사본','예금주 확인 불가','')) + M(2, '제출', 'div', 'big off')),fit=390,of='one'),
 SCR('evid','업종증빙 제출', mob('<h1>업종 확인 자료를 제출해 주세요</h1>' + M(1, card('매장 사진','간판 또는 내부가 보이는 사진','') + '<div style="height:12px"></div><div class="card"><div><b>판매 페이지 주소</b><div style="color:var(--body)">홈페이지, 블로그, SNS</div></div><span class="inp ph" style="height:44px">https://</span></div>') + M(2, '제출', 'div', 'big off')),fit=390,of='one'),
 SCR('fin','제출 완료', res('✓','','제출이 완료되었습니다.'),A(1,'문구','제출한 링크는 재사용 불가'),A(2,'버튼 - 팬톡 문의','팬톡 상담 열림'),fit=390),
 SCR('expire','링크 만료', res('!','x','만료된 링크입니다.'),A(1,'문구','기한 경과, 제출 완료, 담당자가 요청을 취소한 경우 표시'),A(2,'버튼 - 팬톡 문의','팬톡 상담 열림'),fit=390)],
 policyHtml='notes/policy-submit.html', questions=[Q('링크 사용 기간','서류 제출 링크 유지 기간 결정 필요'),Q('본인 확인','링크만으로 제출할지, 전화번호 뒷자리 등 **간단한 확인**을 추가할지 결정 필요')])
# ═════════ 4. 결제취소관리
exec(compile((R/'ui/cancel.py').read_text(encoding='utf-8'), 'cancel.py', 'exec'))
# ═════════ 저장
(R/'pages').mkdir(exist_ok=True); (R/'notes').mkdir(exist_ok=True)
for f in list((R/'pages').glob('*')) + list((R/'notes').glob('*')): f.unlink()
for k, h in P.items(): (R/f'pages/{k}.html').write_text(h, encoding='utf-8')
CHG = '페이앱으로 보내기, 환급내역, 지출결의서 출력, 보증보험 증액필요·증권등록대기 추가'
spec = dict(title='페이앱 운영센터 화면 기획', version='v1.2', date='2026-12-31', revisions=[dict(version='v1.2', date='2026-12-31', reason='운영팀 리뷰', changes=CHG, author='최수빈', reviewer='-'), dict(version='v1.1', date='2026-12-29', reason='-', changes='결제취소관리 추가', author='최수빈', reviewer='-'), dict(version='v1.0', date='2026-12-29', reason='-', changes='최초 작성 (판매자통합관리)', author='최수빈', reviewer='-')], chapters=[
 dict(id='overview', title='개요', icon='book', sheets=[dict(id='ov-main', type='document', title='개요', sections=[dict(title='개정이력', kind='revisions', open=True)] + [dict(title='판매자심사 흐름과 처리상태', kind='html', htmlFile='notes/ov-status.html', open=True), dict(title='결제취소 흐름과 상태', kind='html', htmlFile='notes/ov-cancel.html', open=True)])]),
 dict(id='sellers', divider=True, title='판매자통합관리', icon='grid', sheets=[sh_list, sh_reg, sh_asg]),
 dict(id='detail', title='판매자상세', icon='layout-split', sheets=[d_info, d_doc, d_biz, d_ins, d_pay, d_memo]),
 dict(id='cancel', divider=True, title='결제취소관리', icon='link', sheets=[cq, cdp, crf]),
 dict(id='cdetail', title='결제취소상세', icon='layout-split', sheets=[c_pay, c_dep, c_memo]),
 dict(id='submit', divider=True, title='판매자화면', icon='phone', sheets=[f_send, f_sub, f_agr, f_pick])])
(R/'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
N = lambda n, t: (R/f'notes/{n}.html').write_text(t, encoding='utf-8')
T = lambda h, rows: '<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table></div>\n'
# 정책 내용은 한 줄에 한 가지씩 불릿으로 쓴다(줄바꿈과 문장 단위로 나눔)
bl = lambda v: '<ul>' + ''.join(f'<li>{x}</li>' for x in v.replace('다. ', '다.<br>').split('<br>')) + '</ul>'
L = lambda *rows: '<div class="plist">' + ''.join(f'<div class="plist-row"><span class="plist-k">{k}</span><div class="plist-v">{bl(v)}</div></div>' for k, v in rows) + '</div>\n'
s = lambda t: f'<strong>{t}</strong>'
# 정책 탭은 템플릿 기본형인 2열 표(.plist) 하나만 쓴다. 값별 기준은 한 칸 안에 줄로 나눈다
V = lambda *r: '<br>'.join(f'<strong>{k}</strong>: {v}' for k, v in r)
# 개요 표: 진행단계별로 첫 칸을 합친다
WHO = {RV:'담당자', AP:'담당자(승인만)', WT:'판매자', AU:'시스템, SGI', '-':'-'}
OV = [
 [s('서명대기'),WT,'서명대기','계약서를 보냈고 판매자가 서명하지 않음','서명하면 서류확인'],
 ['',RV,'발송실패','이메일 오류로 계약서가 나가지 않음','이메일 수정 후 재발송'],
 ['',RV,'서명기간만료','유캔싸인 서명 유효기간이 끝남','유효기간 연장 후 재발송'],
 [s('서류확인'),AU,'AI서류검사','AI가 서류를 검사하는 중','통과하면 업종심사'],
 ['',RV,'판독불가','AI가 글자나 서류 종류를 읽지 못함','직접확인 또는 서류 재요청'],
 ['',RV,'정보불일치','서류와 계약서·가입 정보가 다름','직접확인 또는 서류 재요청'],
 ['',RV,'서류누락','필수 서류가 없음','서류 재요청 또는 서류 수동등록'],
 ['',WT,'서류재요청','판매자에게 서류를 다시 요청함','제출하면 AI서류검사'],
 [s('업종심사'),AU,'AI업종조사','AI가 업종을 조사하는 중','승인대기 또는 업종확인'],
 ['',AP,'-','AI가 문제를 찾지 못함','승인하면 심사완료'],
 ['',RV,'업종확인','AI가 확인이 필요하다고 판단함','거절, 업종증빙 요청, 보증보험 신청, 승인'],
 ['',RV,'조사실패','AI 조사가 끝나지 않음','담당자가 직접 확인'],
 ['',WT,'업종증빙요청','업종을 확인할 자료를 판매자에게 요청함','제출하면 업종확인'],
 [s('보증보험'),WT,'동의대기','판매자의 SGI 동의를 기다림. 법인은 이 단계를 건너뜀','동의완료 후 SGI 신청'],
 ['',AU,'SGI심사중','SGI에 신청서를 보내고 가입을 기다림','가입 확인되면 증권등록대기'],
 ['',RV,'SGI보완요청','SGI가 보완을 요청하거나 거절함','보증보험 다시 신청 또는 거절'],
 ['',RV,'증권등록대기','SGI 가입은 끝났고 페이앱에 증권 등록만 남음','증권등록처리하면 심사완료'],
 [s('심사완료'),'-','-','처리할 일이 없음','-'],
 ['',RV,'기준초과','보증보험 없이 건당 50만원 또는 월 매출 500만원을 넘음','보증보험 신청'],
 ['',RV,'한도초과','매출이 가입한 보증금액을 넘음','증액 신청'],
 ['',RV,'갱신확인','보증보험이 만료예정이거나 기간만료됨','갱신 신청 또는 미갱신 처리'],
 ['',RV,'반영실패','정산 변경이 페이앱에 반영되지 않음','다시 처리'],
 ['',WT,'동의대기','증액·갱신을 신청하고 판매자의 SGI 동의를 기다림','동의완료 후 SGI 신청'],
 ['',AU,'SGI심사중','SGI에 증액·갱신 신청서를 보내고 가입을 기다림','가입 확인되면 증권등록대기'],
 ['',RV,'SGI보완요청','SGI가 증액·갱신에 보완을 요청하거나 거절함','보증보험 다시 신청'],
 ['',RV,'증권등록대기','증액·갱신 가입은 끝났고 페이앱에 증권 등록만 남음','증권등록처리하면 처리할 일 없음']]
def ovt():
    """진행단계, 처리상태, 누구 차례는 이어지는 같은 값끼리 셀을 합친다"""
    who = lambda r: '시스템' if r[2][:2]=='AI' else 'SGI' if r[2]=='SGI심사중' else WHO[r[1]]
    h = '<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{x}</th>' for x in ('진행단계','처리상태','누구 차례','사유','기준','다음')) + '</tr></thead><tbody>'
    def span(i, same):
        n = 1
        while i+n < len(OV) and not OV[i+n][0] and same(OV[i+n]): n += 1
        return n
    for i, r in enumerate(OV):
        h += '<tr>' + (f'<td rowspan="{span(i, lambda x: True)}">{r[0]}</td>' if r[0] else '')
        if r[0] or OV[i-1][1] != r[1]:
            n = span(i, lambda x: x[1] == r[1]); h += f'<td rowspan="{n}">{r[1]}</td><td rowspan="{n}">{who(r)}</td>'
        h += ''.join(f'<td>{x}</td>' for x in r[2:]) + '</tr>'
    return h + '</tbody></table></div>\n'
def flow():
    """개요 흐름도. OV에서 처리상태와 사유만 뽑는다. 이미지는 ui/flow.py가 만든다"""
    cols = []
    for r in OV:
        if r[0]: cols.append((re.sub('<.*?>', '', r[0]), []))
        g = cols[-1][1]
        if not g or g[-1][0] != r[1]: g.append((r[1], []))
        if r[2] != '-': g[-1][1].append(r[2])
    go_ = ['서명','서류 통과','보증보험 신청','증권 등록']
    h = '<div class="by"><span>보증보험이 필요 없으면 바로 심사완료</span></div><div class="row">'
    for i, (t, g) in enumerate(cols):
        h += f'<div class="col{" opt" if t=="보증보험" else ""}"><h3><i>{i+1}</i>{t}{"<em>필요 시</em>" if t=="보증보험" else ""}</h3>'
        same = i == 4  # 심사완료의 증액·갱신은 보증보험과 같은 상태를 거치므로 한 줄로 줄인다
        for j, (st, w) in enumerate(g[:2] if same else g):
            if st == '-': h += '<div class="g"><span class="c n">처리할 일 없음</span></div><p class="mid">이용 중 일이 생기면</p>'; continue
            h += f'<div class="g"><span class="c {ST[st]}">{st}</span>' + ''.join(f'<b>{x}</b>' for x in w) + '</div>'
        h += ('<p class="mid">증액·갱신을 신청하면<br>4 보증보험과 같은 순서로 진행</p>' if same else '') + '</div>' + (f'<div class="ar"><span>{go_[i]}</span><svg width="44" height="12"><path d="M0 6H40M34 1l6 5-6 5" fill="none" stroke="#171717" stroke-width="1.6"/></svg></div>' if i < 4 else '')
    key = ''.join(f'<div><span class="c {k}">{t}</span>{d}</div>' for t, k, d in ((RV,'o','담당자가 확인할 일'),(AP,'k','담당자가 승인만 하면 끝'),(WT,'v','판매자 답을 기다림'),(AU,'x','시스템이나 SGI가 처리 중')))
    css = """*{box-sizing:border-box;margin:0}body{width:1600px;padding:40px;background:#fff;color:#171717;font:16px/1.5 Pretendard,"Noto Sans CJK KR",sans-serif}
h2{font-size:26px;margin-bottom:14px}.key{display:flex;gap:28px;margin-bottom:26px;font-size:16px}.key div{display:flex;align-items:center;gap:8px}
.c{display:inline-block;padding:3px 11px;border-radius:99px;font-weight:700;font-size:15px;white-space:nowrap}.o{background:#ffefcf;color:#ab570a}.k{background:#d3e5ff;color:#0761d1}.v{background:#d8ccf1;color:#4c2889}.x{background:#ebebeb;color:#4d4d4d}.n{background:#fff;color:#4d4d4d;border:1px solid #c9c9c9}
.by{position:relative;height:42px;margin:0 122px 0 784px;border:2px dashed #8f8f8f;border-bottom:0;border-radius:12px 12px 0 0}.by:after{content:"";position:absolute;right:-7px;bottom:-3px;border:6px solid transparent;border-top:9px solid #8f8f8f;border-bottom:0}.by span{position:absolute;top:-13px;left:50%;transform:translateX(-50%);background:#fff;padding:0 10px;white-space:nowrap;font-weight:600;color:#4d4d4d}
.row{display:flex;align-items:stretch}.col{flex:1;border:1.5px solid #c9c9c9;border-radius:12px;padding:16px 14px;background:#fff}.opt{border-style:dashed}
h3{display:flex;align-items:center;gap:8px;font-size:20px;margin-bottom:14px}h3 i{width:26px;height:26px;border-radius:99px;background:#171717;color:#fff;font:700 15px/26px inherit;font-style:normal;text-align:center;font-size:15px;line-height:26px}h3 em{font-style:normal;font-size:14px;font-weight:500;color:#666}
.g{padding:10px 0;border-top:1px solid #ebebeb}.g b{display:block;font-weight:500;font-size:17px;margin:5px 0 0 4px}.mid{padding:8px 0;font-size:15px;color:#4d4d4d;border-top:1px solid #ebebeb}
.ar{width:84px;flex:none;display:flex;flex-direction:column;align-items:center;padding-top:16px;gap:2px}.ar span{font-size:13px;color:#4d4d4d;white-space:nowrap;order:2}"""
    return f'<!doctype html><meta charset="utf-8"><style>{css}</style><h2>판매자심사 흐름</h2><div class="key">{key}</div>{h}</div>'
(R / 'ui/flow.html').write_text(flow(), encoding='utf-8')
N('ov-status', '<p><img src="ui/ov-flow.png" alt="판매자심사 흐름: 진행단계별 처리상태와 사유" style="width:100%;height:auto"></p>\n' + ovt())
# 정책 탭: 화면이나 디스크립션으로 알 수 있는 내용은 쓰지 않는다. 해당 탭에만 적용되는 기준만 쓴다
N('policy-list', L(('개인정보 가림','목록: 이름, 전화번호, 이메일, 계좌번호 일부 가림<br>사업자 정보는 가리지 않음'),('보증보험 탭 대상','보증보험 단계 판매자<br>심사완료 중 가입, 증액, 갱신 업무가 있는 판매자'),('동시 처리','다른 담당자가 먼저 처리한 건은 처리하지 않고 최신 상태로 갱신')))
N('policy-register', L(('등록 대상','우편 서류, 자동 접수되지 않은 유캔싸인·메일 서류'),('접수 우선순위','유캔싸인 발송 후라도 메일·우편 서류가 먼저 오면 그 서류로 진행')))
N('policy-assign', L(('자동 지정 기준','사업자등록번호, 상호명, 전화번호, 이메일로 조회<br>1명이면 자동 지정, 없거나 2명 이상이면 판매자미확인'),('아직 가입하지 않은 판매자','미확인에 두면 이후 가입한 판매자와 자동 재비교')))
N('policy-detail', L(('처음 여는 탭','서명대기·서류확인: 계약·서류<br>업종심사: 업종심사<br>보증보험: 보증보험<br>심사완료: 기본정보')))
N('policy-doc', L(('검사결과 기준',V(('일치','서류 종류가 맞고, 읽은 값이 계약서·가입 정보와 모두 같음'),('정보불일치','읽은 값이 계약서·가입 정보와 다름'),('판독불가','흐림, 빛 반사, 잘림, 암호 파일로 읽지 못했거나 서류 종류를 알 수 없음'),('서류누락','필수 서류가 없음'))),('필수 서류',V(('사업자(법인)','계약서, 법인인감증명서, 사업자등록증, 법인 통장 사본'),('사업자(개인)','계약서, 사업자등록증, 신분증(앞/뒷면), 통장 사본'),('개인판매자','계약서, 신분증(앞/뒷면), 통장 사본'))),('자동 재요청','서류 종류나 명의가 명확히 다르면 자동 재요청<br>판독불가는 담당자가 먼저 확인')))
N('policy-biz', L(('승인대기 기준','실물 상품을 파는 일반 상거래<br>사업자 정보가 가입 정보와 같음<br>가입할 때 적은 금액이 보증보험 필수 기준 이하 등'),('검토필요 기준','무형 상품, 성인 콘텐츠 등 위험 업종<br>판매 상품을 확인할 수 없음<br>가입할 때 적은 금액이 보증보험 필수 기준(건당 50만원 또는 월 매출 500만원) 초과 등')))
N('policy-ins', L(('보증보험상태 기준',V(('가입필요','보증보험이 없고 새로 가입해야 함'),('증액필요','매출이 가입한 보증금액을 넘어 증액해야 함'),('가입완료','가입이 확인됐고 만료까지 3개월 넘게 남음'),('만료예정','만료까지 3개월 이하로 남음'),('기간만료','보증보험 기간이 끝남'))),('보증보험 기준',V(('필수','건당 50만원 또는 월 매출 500만원 초과'),('요청 가능','비실물 거래, 리스크 업종은 기준 금액 이하도 요청 가능'))),('SGI 동의 대상',V(('동의 필요','사업자(개인), 개인판매자'),('동의 안 함','사업자(법인)'))),('정산여부','기준초과, 한도초과, 기간만료여도 자동 변경 안 함<br>증권등록처리 시 정산가능으로 변경'),('진행단계','심사완료 판매자는 증액·갱신 중에도 심사완료 유지')))
N('policy-pay', L(('정산여부 변경',V(('담당자 처리','업종심사 승인과 증권등록처리는 정산가능, 거절은 정산불가, 그 외에는 정산 변경에서 선택'),('자동 변경 안 함','기준초과, 한도초과, 기간만료, 미갱신 처리'))),('정산불가 사유',V(('시스템 지정','심사미완료'),('담당자 선택','심사거절, 보증보험가입필요, 보증보험기간만료, 민원 확인 등'),('직접 입력','기타'))),('반영 실패','이전 정산여부 유지, 검토필요(반영실패)로 표시')))
N('policy-submit', L(('제출 링크','요청할 때마다 새로 생성<br>다시 요청하면 이전 링크 만료')))
N('policy-agree', L(('동의 확인','SGI 동의 여부 조회 불가. 판매자의 동의완료 기준으로 진행'),('동의 시점','신규, 증액, 갱신 신청 시마다 동의 필요')))
cancel_notes()
print(len(P), '화면')
