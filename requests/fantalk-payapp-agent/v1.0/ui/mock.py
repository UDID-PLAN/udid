#!/usr/bin/env python3
"""화면 이미지 생성: 예시 화면 HTML을 그려 ../assets/*.webp 로 캡처하고 번호 좌표(%)를 marks.json 으로 저장한다.
사용: python3 mock.py   (playwright, Pillow 필요). 화면의 판매자 정보는 모두 가공한 예시다."""
import io, json, os, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = Path(__file__).parent; OUT = HERE.parent / 'assets'; OUT.mkdir(exist_ok=True)
CSS = """
*{box-sizing:border-box;margin:0;padding:0}body{font-family:'Noto Sans KR','Noto Sans CJK KR',sans-serif;font-size:13px;color:#111827;background:#fff;line-height:1.45;letter-spacing:-.01em}
.top{height:54px;border-bottom:1px solid #d1d5db;display:flex;align-items:center;padding:0 20px;gap:14px}.top b{font-size:17px}.sp{flex:1}
.wrap{display:flex;height:calc(100vh - 54px)}.lnb{width:186px;border-right:1px solid #d1d5db;padding:12px 10px;flex:none}
.lnb div.i{height:40px;border-radius:6px;display:flex;align-items:center;justify-content:space-between;padding:0 10px;font-size:14px}.lnb .on{background:#eff6ff;color:#2563eb;font-weight:700}.lnb hr{border:0;border-top:1px solid #d1d5db;margin:8px 4px}
.cnt{border-radius:10px;padding:1px 7px;font-size:12px;font-weight:700;background:#dbeafe;color:#2563eb}
.main{flex:1;min-width:0;display:flex;flex-direction:column}
.tabs{height:52px;border-bottom:1px solid #d1d5db;display:flex;gap:30px;padding:0 20px;flex:none}.tabs span.t{display:flex;align-items:center;gap:6px;font-size:16px;font-weight:700;color:#374151;border-bottom:3px solid transparent}.tabs span.t.on{color:#2563eb;border-color:#2563eb}.tabs .cnt{background:#fee2e2;color:#b91c1c}
.filt{height:56px;display:flex;align-items:center;gap:8px;padding:0 20px;flex:none}.grp{display:flex;gap:8px;align-items:center}
.pill{height:32px;border:1px solid #d1d5db;border-radius:16px;padding:0 14px;display:inline-flex;align-items:center;gap:5px;white-space:nowrap}.pill.on{background:#111827;border-color:#111827;color:#fff;font-weight:700}
.btn{height:32px;border:1px solid #d1d5db;border-radius:6px;padding:0 12px;display:inline-flex;align-items:center;justify-content:center;background:#fff;white-space:nowrap}.btn.p{background:#2563eb;border-color:#2563eb;color:#fff;font-weight:700}.btn.b{border-color:#93c5fd;color:#2563eb}.btn.r{border-color:#fca5a5;color:#b91c1c}.btn.dis{background:#f3f4f6;color:#9ca3af;border-color:#e5e7eb}
.inp{height:34px;border:1px solid #d1d5db;border-radius:6px;padding:0 12px;display:flex;align-items:center;background:#fff;color:#111827}.inp.ph{color:#9ca3af}.inp.f{border:2px solid #2563eb}
table{border-collapse:collapse;width:100%;table-layout:fixed}th{background:#f3f4f6;text-align:left;font-size:12px;color:#4b5563;height:36px;padding:0 10px}td{padding:9px 10px;border-bottom:1px solid #e5e7eb;vertical-align:middle;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}td small,.s{display:block;font-size:12px;color:#6b7280;overflow:hidden;text-overflow:ellipsis}
.nm{color:#2563eb;font-weight:700;font-size:14px}.bold{font-weight:700}
.c{display:inline-flex;align-items:center;height:20px;border-radius:10px;padding:0 8px;font-size:11.5px;font-weight:700;margin-right:4px;white-space:nowrap}
.o{background:#ffedd5;color:#b45309}.u{background:#ede9fe;color:#6d28d9}.g{background:#f3f4f6;color:#4b5563}.k{background:#dbeafe;color:#1d4ed8}.r{background:#fee2e2;color:#b91c1c}.n{background:#d1fae5;color:#047857}.w{background:#fff;color:#4b5563;border:1px solid #d1d5db}
.ck{width:16px;height:16px;border:1px solid #9ca3af;border-radius:3px;display:inline-flex;align-items:center;justify-content:center;font-size:11px;color:#fff}.ck.y{background:#2563eb;border-color:#2563eb}.ck.d{background:#f3f4f6;border-color:#e5e7eb}
.scr{flex:1;min-height:0;overflow:hidden;position:relative}.scr table{width:auto}.vb{position:absolute;right:2px;top:40px;width:7px;height:150px;border-radius:4px;background:#c4c9d1}.hb{position:absolute;left:4px;bottom:2px;height:7px;width:95%;border-radius:4px;background:#c4c9d1}.btn.sm{padding:0 10px}
.pg{border-top:1px solid #d1d5db;background:#fff;flex:none;height:44px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;color:#6b7280}
.box{margin:0 20px 12px;border:1px solid #fdba74;background:#fff7ed;border-radius:8px;padding:10px 14px;display:flex;align-items:center;gap:12px}
.dim{position:fixed;inset:0;background:rgba(17,24,39,.45);display:flex;align-items:center;justify-content:center}.dim.two{background:rgba(17,24,39,.35)}
.modal{background:#fff;border-radius:10px;width:1180px;height:700px;display:flex;flex-direction:column;overflow:hidden}.pop{background:#fff;border-radius:10px;width:560px;padding:0;box-shadow:0 10px 40px rgba(0,0,0,.3)}
.ph1{height:56px;display:flex;align-items:center;gap:10px;padding:0 22px;border-bottom:1px solid #e5e7eb;font-size:17px;font-weight:700}.x{font-size:18px;color:#6b7280;font-weight:400}
.pb{padding:18px 22px;display:flex;flex-direction:column;gap:14px}.pf{padding:14px 22px;border-top:1px solid #e5e7eb;display:flex;justify-content:flex-end;gap:8px}
.lb{font-weight:700;margin-bottom:6px}.row{display:flex;gap:10px}.row>*{flex:1}
.step{display:flex;padding:14px 22px;gap:8px;border-bottom:1px solid #e5e7eb}.step div{flex:1;text-align:center;border-radius:8px;padding:7px 0;background:#f9fafb;color:#6b7280}.step .on{background:#2563eb;color:#fff;font-weight:700}.step .dn{background:#eff6ff;color:#1d4ed8}.step small{display:block;font-size:12px;font-weight:400}
.todo{margin:14px 22px 0;border:1px solid #93c5fd;background:#eff6ff;border-radius:8px;padding:12px 16px;display:flex;align-items:center;gap:10px}.todo .a{display:flex;gap:8px}
.tb2{display:flex;gap:26px;padding:0 22px;border-bottom:1px solid #d1d5db;margin-top:12px}.tb2 span{padding:9px 0;font-size:14.5px;font-weight:700;color:#4b5563;border-bottom:3px solid transparent}.tb2 .on{color:#2563eb;border-color:#2563eb}
.body{padding:16px 22px;flex:1;overflow:hidden}.cols{display:flex;gap:18px;height:100%}.h{font-weight:700;font-size:15px;margin-bottom:8px}
.kv{display:grid;grid-template-columns:110px 1fr 110px 1fr;border-top:1px solid #e5e7eb}.kv>*{padding:9px 10px;border-bottom:1px solid #e5e7eb}.kv>:nth-child(odd){background:#f9fafb;color:#6b7280}
.doc{border:1px solid #d1d5db;background:#f3f4f6;border-radius:8px;height:330px;display:flex;align-items:center;justify-content:center}.paper{width:300px;height:290px;background:#fff;border:1px solid #d1d5db;padding:22px;font-size:13px;line-height:2}.hl{background:#fef08a;outline:2px solid #f59e0b}
.th{display:flex;gap:8px;margin-bottom:10px}.th span{border:1px solid #d1d5db;border-radius:6px;padding:6px 12px}.th .on{border:2px solid #2563eb;color:#2563eb;font-weight:700}
.sel{border:1px solid #d1d5db;border-radius:8px}.sel div{padding:9px 14px;border-bottom:1px solid #e5e7eb;display:flex;gap:10px;align-items:center}.sel div:last-child{border:0}.sel .on{background:#eff6ff}
.rd{width:16px;height:16px;border:1px solid #9ca3af;border-radius:50%;display:inline-block;flex:none}.rd.y{border:5px solid #2563eb}
.up{border:1px dashed #9ca3af;border-radius:8px;padding:16px;background:#f9fafb;display:flex;align-items:center;justify-content:space-between}
.ta{border:1px solid #d1d5db;border-radius:6px;padding:10px 12px;min-height:64px}.help{font-size:12px;color:#6b7280}
.tl{border-left:2px solid #d1d5db;padding-left:16px;display:flex;flex-direction:column;gap:14px}
.m{padding:0 20px 24px;font-size:15px}.m h1{font-size:21px;line-height:1.4;margin:22px 0 8px}.m .card{border:1px solid #d1d5db;border-radius:12px;padding:16px;margin-top:14px}.m .big{height:50px;border-radius:10px;background:#2563eb;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:18px;font-size:16px}.m .big.dis{background:#e5e7eb;color:#9ca3af}.mt{height:54px;border-bottom:1px solid #e5e7eb;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:16px}
"""
def c(t, k): return f'<span class="c {k}">{t}</span>'
RV = c('검토필요', 'o'); WT = c('회신대기', 'u'); AU = c('자동처리중', 'g'); AP = c('승인대기', 'k')
def S(l, i, kind, rep, no, ad1, ad2, joined, stage, st, why, ok, okwhy, ins, amt, exp, sale, memo, by):
    n = f'{i:02d}'
    return dict(n=f'판매자{l}', id=f'sample{n}', kind=kind, rep=rep, no=(f'123-45-***{n}' if no else '-'), tel=f'010-****-00{n}', em=f's{l.lower()}****@sample.com', a1=ad1, a2=ad2, joined=joined, stage=stage, st=st, why=why, ok=ok, okwhy=okwhy, ins=ins, amt=amt, exp=exp, sale=sale, memo=memo, by=by)
OK = '정산가능'; NO = '정산불가'; B4 = '심사미완료'; P1 = '개인'; P2 = '개인사업자'; P3 = '법인사업자'
ROWS = [
 S('V',19,P2,'윤*아',1,'서울 마포구','양화로 ***','2026-12-18','서명대기',RV,'장기미회신',NO,B4,'','','','','다른 이메일로 다시 보냄','담당자B · 12-28 09:20'),
 S('U',20,P1,'서*윤',0,'광주 북구','첨단로 ***','2026-12-27','서명대기',RV,'발송실패',NO,B4,'','','','','이메일 주소 확인 중','담당자B · 12-28 09:05'),
 S('W',21,P3,'문*호',1,'서울 송파구','올림픽로 ***','2026-12-27','서명대기',WT,'서명대기',NO,B4,'','','','','',''),
 S('X',22,P2,'안*정',1,'경기 수원시','광교로 ***','2026-12-26','서명대기',WT,'서명대기',NO,B4,'','','','42,000원','',''),
 S('A',1,P2,'홍*동',1,'서울 강남구','테헤란로 ***','2026-12-18','서류확인',RV,'판독불가',NO,B4,'','','','','통장 예금주 확인 중','담당자B · 12-28 09:42'),
 S('E',5,P2,'최*진',1,'충남 천안시','불당로 ***','2026-12-11','서류확인',RV,'정보불일치',NO,B4,'','','','118,000원','사업자번호 다시 확인','담당자B · 12-27 14:25'),
 S('N',13,P3,'배*린',1,'서울 영등포구','여의대로 ***','2026-12-20','서류확인',WT,'파일재요청',NO,B4,'','','','','통장 사본 다시 요청함','담당자B · 12-27 11:10'),
 S('M',12,P3,'문*석',1,'대구 수성구','달구벌대로 ***','2026-12-27','서류확인',AU,'AI서류검사',NO,B4,'','','','','',''),
 S('F',6,P3,'정*우',1,'경기 성남시','판교로 ***','2026-12-15','업종심사',RV,'업종확인',NO,B4,'','','','','환불 기준 확인 필요','담당자A · 12-27 15:02'),
 S('C',3,P1,'이*영',0,'서울 은평구','은평로 ***','2026-12-16','업종심사',AP,'',NO,B4,'','','','','',''),
 S('K',10,P2,'임*아',1,'강원 춘천시','춘천로 ***','2026-12-14','업종심사',AP,'',NO,B4,'','','','86,000원','',''),
 S('L',11,P3,'서*라',1,'서울 성동구','성수이로 ***','2026-12-26','업종심사',AU,'AI업종조사',NO,B4,'','','','','',''),
 S('J',9,P2,'강*수',1,'부산 해운대구','센텀로 ***','2026-12-20','보증보험',WT,'동의대기',NO,B4,'가입필요','5,000만 원','','','조건 협의 완료','담당자A · 12-28 10:05'),
 S('G',7,P3,'오*정',1,'대전 유성구','대학로 ***','2025-08-29','심사완료',RV,'증액필요',NO,'보증보험가입필요','가입필요','1,000만 원','2027-08-30','14,200,000원','2,000만 원으로 협의','담당자C · 12-28 09:40'),
 S('H',8,P3,'윤*호',1,'인천 남동구','인하로 ***','2026-10-17','심사완료',RV,'신규필요',NO,'보증보험가입필요','가입필요','','','7,200,000원','금액 안내함','담당자C · 12-27 17:09'),
 S('B',2,P3,'김*수',1,'서울 서초구','서초대로 ***','2026-01-19','심사완료',RV,'갱신확인',OK,'','만료예정','1,000만 원','2027-01-20','5,310,000원','1월 초 연락 예정','담당자C · 12-26 13:30'),
 S('P',14,P2,'조*현',1,'전북 전주시','효자로 ***','2025-12-19','심사완료',RV,'갱신확인',NO,'보증보험기간만료','기간만료','1,000만 원','2026-12-20','6,310,000원','갱신 의사 확인 중','담당자C · 12-24 10:00'),
 S('D',4,P3,'박*민',1,'인천 연수구','송도대로 ***','2025-11-28','심사완료','','',OK,'','가입완료','3,000만 원','2027-11-30','8,430,000원','간편결제 추가 요청 처리','담당자A · 12-19 16:31'),
 S('Q',15,P2,'한*솔',1,'경남 창원시','원이대로 ***','2025-12-07','심사완료','','',OK,'','','','','840,000원','매출 감소로 갱신 안 함','담당자C · 12-10 14:20'),
 S('R',16,P1,'남*진',0,'서울 관악구','관악로 ***','2026-12-20','심사완료','','',NO,'심사거절','','','','','취급 제한 업종','담당자A · 12-22 11:15'),
 S('T',18,P2,'신*우',1,'울산 남구','삼산로 ***','2026-05-01','심사완료','','',NO,'기타: 판매자 요청','가입완료','500만 원','2027-05-02','1,120,000원','1월 중 재개 여부 확인','담당자A · 12-23 16:20'),
]
D = {x['n'][3:]: x for x in ROWS}
AD = [('서울 노원구','동일로 ***'),('경기 고양시','중앙로 ***'),('부산 사하구','낙동대로 ***'),('제주 제주시','연삼로 ***'),('경북 포항시','중흥로 ***'),('서울 강서구','공항대로 ***')]
def fill(keys, stage, st, why, n=10, **kw):
    """목록이 화면을 채우도록 예시 판매자를 덧붙인다."""
    keys = list(keys)
    while len(keys) < n:
        i = 23 + len(D); a = AD[i % 6]; k = str(i)
        base = dict(ym='2026-12', ok=NO, okwhy=B4, ins='', amt='', exp='', sale='')
        base.update(kw)
        D[k] = S(k, i, [P2,P3][i%2], ['권*정','양*수','노*희','유*준','하*은','구*모'][i%6], 1, *a, f'{base["ym"]}-{26-i%14:02d}', stage, st, why, base['ok'], base['okwhy'], base['ins'], base['amt'], base['exp'], base['sale'], '', '')
        keys.append(k)
    return keys
COLS = [('chk',36),('판매자',108),('사업자정보',148),('연락처',150),('주소',102),('가입일',92),('진행단계',80),('처리상태',102),('정산여부',128),('보증보험상태',98),('보증금액 / 만료일',118),('최근 30일 매출',106),('최근메모',176)]
def two(a, b, cls=''):
    a = a or '-'; return a + (f'<small>{b}</small>' if b and b != '-' else '')
INS = {'가입필요':'o','만료예정':'o','기간만료':'r','가입완료':'n'}
def table(keys, chk=None, m=None):
    m = m or {}
    h = '<table style="width:1444px"><colgroup>' + ''.join(f'<col style="width:{w}px">' for _, w in COLS) + '</colgroup><thead><tr>'
    for n, _ in COLS: h += f'<th>{"<span class=ck></span>" if n=="chk" else n}</th>'
    h += '</tr></thead><tbody>'
    for i, k in enumerate(keys):
        r = D[k]; ck = '' if chk is None else (' y' if chk.get(k) == 1 else ' d')
        f = i == 0; g = lambda n: mk(m.get(n) if f else None) or mk(m.get(n + k))
        h += f'''<tr{mk(m.get("row"+k))}><td><span class="ck{ck}">{"✓" if ck==" y" else ""}</span></td><td{g("name")}><span class="nm">{r["n"]}</span><small>{r["id"]}</small></td><td>{two(r["n"]+" 상호 · "+r["rep"], r["no"] if r["no"]!="-" else r["kind"])}</td><td>{two(r["tel"], r["em"])}</td><td>{two(r["a1"], r["a2"])}</td><td>{r["joined"]}</td><td class="bold"{g("stage")}>{r["stage"]}</td><td{g("st")}>{two(r["st"], r["why"])}</td><td{g("ok")}>{two(c(r["ok"], "n" if r["ok"]==OK else "g"), r["okwhy"])}</td><td{g("ins")}>{c(r["ins"], INS[r["ins"]]) if r["ins"] else "-"}</td><td{g("amt")}>{two(r["amt"], r["exp"])}</td><td>{r["sale"] or "-"}</td><td{g("memo")}>{two(r["memo"], r["by"])}</td></tr>'''
    return h + '</tbody></table>'
def mk(n): return f' data-m="{n}"' if n else ''
TABS = [('전체',''),('서명대기','14'),('서류확인','9'),('업종심사','14'),('보증보험','12'),('심사완료','')]
PERIOD = ['당일','3일','일주일','1개월','2개월','3개월','6개월']
def page(on, filt, tbl, total, m=None, extra='', over='', empty=False, right=''):
    m = m or {}
    t = ''.join(f'<span class="t{" on" if n==on else ""}">{n}{f"<span class=cnt>{k}</span>" if k else ""}</span>' for n, k in TABS)
    per = ''.join(f'<span class="btn sm">{x}</span>' for x in PERIOD)
    return f'''<div class="top"><b>페이앱 운영센터</b><span class="btn">페이앱 ▾</span><span class="sp"></span><span>담당자A</span><span class="btn">로그아웃</span></div>
<div class="wrap"><div class="lnb"><div class="i on">판매자통합관리</div><hr><div class="i">입금취소관리</div><hr><div class="i">문의</div><div class="i">현황</div><div class="i">설정</div></div>
<div class="main"><div class="tabs"><div style="display:flex;gap:30px"{mk(m.get('tabs'))}>{t}</div><span class="sp"></span><span style="display:flex;align-items:center"><span class="btn b"{mk(m.get('add'))}>계약서 수동등록</span></span></div>
<div class="filt" style="height:50px"><div class="grp"{mk(m.get('date'))}><span class="bold">가입일</span><span class="inp ph" style="height:32px;width:112px">시작일</span>~<span class="inp ph" style="height:32px;width:112px">종료일</span><span class="grp" style="gap:4px">{per}</span></div><span class="sp"></span><div class="inp ph" style="width:300px"{mk(m.get('q'))}>판매자명, 아이디, 전화번호, 등록번호</div></div>
<div class="filt" style="height:46px;padding-bottom:6px"><div class="grp"{mk(m.get('filt'))}>{filt}</div><span class="sp"></span>{right}<span style="color:#4b5563">{total}</span><span class="btn"{mk(m.get('size'))}>50개 보기 ▾</span><span class="btn"{mk(m.get('col'))}>컬럼 설정</span></div>
{extra}<div class="scr">{tbl}{'' if empty else '<i class="vb"></i><i class="hb"></i>'}</div><div class="pg"{mk(m.get('page'))}><span></span><span>{'‹ &nbsp; <b>1</b> &nbsp; ›' if empty else '‹ &nbsp; <b style="color:#2563eb">1</b> &nbsp; 2 &nbsp; 3 &nbsp; ›'}</span><span></span></div></div></div>{over}'''
def F(*a): return ''.join(f'<span class="pill{" on" if i==0 else ""}">{x}</span>' for i, x in enumerate(a))
def dd(x): return f'<span class="btn">{x} ▾</span>'
P = {}
FILT = {'서명대기':('전체 31','검토필요 14','회신대기 17'),'서류확인':('전체 26','검토필요 9','회신대기 11','자동처리중 6'),'업종심사':('전체 20','승인대기 9','검토필요 5','자동처리중 6'),'보증보험':('전체 27','가입필요 16','만료예정 8','기간만료 3'),'심사완료':('전체 1,204','정산가능 1,150','정산불가 54')}
def lst(on, keys, m=None, chk=None, extra='', over='', more='', right='', tm=None):
    return page(on, F(*FILT[on]) + more, table(keys, chk, tm), '총 ' + FILT[on][0].split()[1] + '명', m, extra, over, right=right)
UNL = '<div class="box" data-m="2"><span class="c o" style="margin:0">판매자미확인</span><span class="bold">3건</span><span>어느 판매자의 계약서인지 확인이 필요합니다.</span><span class="sp"></span><span class="btn b">판매자 지정</span></div>'
KS = fill(['U','V','W','X'],'서명대기',WT,'서명대기'); KD = fill(['A','E','N','M'],'서류확인',AU,'AI서류검사')
KZ = fill(['F','C','K','L'],'업종심사',AU,'AI업종조사'); KI = fill(['G','H','J','B','P'],'심사완료',RV,'갱신확인',ok=OK,okwhy='',ym='2026-01',ins='만료예정',amt='1,000만 원',exp='2027-01-25',sale='3,240,000원')
KF = fill(['D','B','Q','G','P','R','T'],'심사완료','','',ok=OK,okwhy='',ym='2026-03',sale='1,870,000원')
P['list-all'] = page('전체', F('전체','정산가능','정산불가'), table(['V','A','F','J','G','B','P','D','R','Q'], None, {'nameA':5,'stageA':6,'stA':7,'okA':8,'insJ':9,'memoA':10}), '총 1,288명', {'tabs':1,'date':2,'q':3,'filt':4,'add':11,'size':12,'col':13,'page':14})
P['list-sign'] = lst('서명대기', KS, {'filt':1}, tm={'stU':2,'stV':3,'stW':4})
P['list-doc'] = lst('서류확인', KD, {'filt':1}, extra=UNL, tm={'stA':3,'stN':4,'stM':5})
P['list-biz'] = lst('업종심사', KZ, {'filt':1}, {'C':1,'K':1}, right='<span class="btn p" data-m="3">선택한 2건 승인</span>', tm={'stF':4,'stC':2,'stK':2,'stL':5})
P['list-ins'] = lst('보증보험', KI, {'filt':1}, tm={'insG':2,'stJ':3,'insB':4,'insP':5})
P['list-done'] = lst('심사완료', KF, {'filt':1}, more=dd('정산불가 사유 전체'), tm={'okD':2,'okG':3,'okP':3,'okR':3,'okT':4})
def pop(title, body, foot, w=560, cls=''): return f'<div class="dim {cls}"><div class="pop" style="width:{w}px"><div class="ph1">{title}<span class="sp"></span><span class="x">✕</span></div><div class="pb">{body}</div><div class="pf">{foot}</div></div></div>'
P['list-bulk'] = lst('업종심사', KZ, None, {'C':1,'K':1}, right='<span class="btn p">선택한 2건 승인</span>', over='<div class="dim"><div class="pop" style="width:360px"><div style="padding:32px 22px 26px;text-align:center;font-size:16px" data-m="1">선택한 2건을 승인하시겠습니까?</div><div class="pf" style="justify-content:center"><span class="btn" style="width:100px">취소</span><span class="btn p" style="width:100px" data-m="2">확인</span></div></div></div>')
P['list-empty'] = page('서류확인', F('전체 0','검토필요 0','회신대기 0','자동처리중 0'), '<div style="padding:170px 0;text-align:center;font-size:15px;color:#6b7280"><span data-m="1">데이터가 없습니다.</span></div>', '총 0명', empty=True)
# ── 판매자 상세
ST = ['서명대기','서류확인','업종심사','보증보험','심사완료']
def detail(k, stage, todo, btns, tab, body, dates, over='', m=None, pos='1 / 9'):
    r = D[k]; m = m or {}; i = ST.index(stage)
    st = ''.join(f'<div class="{"on" if j==i else "dn" if j<i else ""}">{s}<small>{dates[j]}</small></div>' for j, s in enumerate(ST))
    tb = ''.join(f'<span class="{"on" if t==tab else ""}">{t}</span>' for t in ['기본 정보','계약·서류','보증보험','결제·정산','메모·이력'])
    return page(stage, F(*FILT[stage]), table([k]+[x for x in ['A','E','N','M','F','C','K','L','W','X'] if x!=k]), '', None, '', f'''<div class="dim"><div class="modal"><div class="ph1"><span{mk(m.get('head'))}>{r["n"]} <span style="font-size:13px;font-weight:400;color:#6b7280">{r["id"]} · {r["kind"]} · {r["tel"]}</span></span><span class="sp"></span><span style="font-size:13px;font-weight:400"{mk(m.get('nav'))}>{pos} &nbsp;<span class="btn">‹</span> <span class="btn">›</span></span><span class="x">✕</span></div>
<div class="step"{mk(m.get('step'))}>{st}</div><div class="todo"><div{mk(m.get('todo'))}>{todo}</div><span class="sp"></span><div class="a"{mk(m.get('btn'))}>{btns}</div></div><div class="tb2"{mk(m.get('tab'))}>{tb}</div><div class="body">{body}</div></div></div>{over}''')
def b(t, k='b'): return f'<span class="btn {k}">{t}</span>'
sign_body = '''<div class="h">계약서 발송 이력</div><table data-m="4"><thead><tr><th style="width:70px">회차</th><th>발송 시각</th><th>방법</th><th>받는 곳</th><th>보낸 사람</th><th>결과</th></tr></thead><tbody><tr><td>3회</td><td>2026-12-28 09:20</td><td>이메일</td><td>sv****@sample.com</td><td>담당자B</td><td>발송됨</td></tr><tr><td>2회</td><td>2026-12-24 10:00</td><td>알림톡 · 이메일</td><td>010-****-0019</td><td>시스템</td><td>미서명</td></tr><tr><td>1회</td><td>2026-12-18 14:02</td><td>이메일</td><td>sv****@sample.com</td><td>시스템</td><td>미서명</td></tr></tbody></table><div class="h" style="margin-top:20px">받는 곳</div><div class="kv" data-m="5"><div>가입 이메일</div><div>sv****@sample.com</div><div>휴대폰</div><div>010-****-0019</div><div>발송 동의</div><div>동의</div><div>다음 재안내</div><div>2027-01-01 10:00</div></div>'''
P['dt-sign'] = detail('V','서명대기',RV+c('장기미회신','w')+'계약서를 3회 보냈지만 서명하지 않았습니다.',b('계약서 재발송','p')+b('계약서 수동등록'),'계약·서류',sign_body,['3회 발송','-','-','-','-'],m={'head':1,'step':2,'btn':3,'nav':6},pos='2 / 14')
def cmp(rows):
    return '<table><thead><tr><th style="width:90px">항목</th><th>가입 정보</th><th>서류에서 읽은 값</th><th style="width:96px">결과</th></tr></thead><tbody>' + ''.join(f'<tr><td>{a}</td><td>{x}</td><td>{y}</td><td>{z}</td></tr>' for a, x, y, z in rows) + '</tbody></table>'
G = c('일치','n')
def docs(on='통장 사본'): return '<div class="th" data-m="3">' + ''.join(f'<span class="{"on" if t==on else ""}">{t}{" ⚠" if t in w else ""}</span>' for w in [('통장 사본',)] for t in ['계약서','사업자등록증','신분증','통장 사본']) + '</div>'
doc_body = f'''<div class="cols"><div style="width:500px;flex:none">{docs()}<div class="doc" data-m="4"><div class="paper"><b style="font-size:16px">통장 사본</b><br>은행 &nbsp; 샘플은행<br>계좌번호 &nbsp; 123-****-****01<br><span class="hl">예금주 &nbsp; 판*자A</span></div></div><div class="row" style="margin-top:8px"><span class="btn">확대</span><span class="btn">회전</span><span class="btn">원본 받기</span></div></div><div style="flex:1" data-m="5">{cmp([("은행","샘플은행","샘플은행",G),("계좌번호","123-****-****01","123-****-****01",G),("예금주","판매자A",'<span class="inp ph" style="height:28px">직접 입력</span>',c("판독불가","o")),("대표자","홍*동","홍*동",G),("등록번호","123-45-***01","123-45-***01",G)])}<div class="help" style="margin-top:10px">직접 입력한 값은 처리자와 시각이 이력에 남습니다.</div></div></div>'''
P['dt-doc'] = detail('A','서류확인',RV+c('판독불가','w')+'통장 사본의 예금주를 읽지 못했습니다.',b('검토 완료','p')+b('파일재요청')+b('계약서 재발송')+b('판매자 변경',''),'계약·서류',doc_body,['12-18 서명','확인 1건','-','-','-'],m={'todo':1,'btn':2})
biz_body = '''<div class="cols"><div style="flex:1" data-m="3"><div class="h">AI 업종 조사</div><div class="kv" style="grid-template-columns:110px 1fr"><div>판매 상품</div><div>온라인 콘텐츠 정기결제</div><div>판매 채널</div><div>자사 홈페이지, 인스타그램</div><div>운영 기간</div><div>약 1년 6개월</div><div>사업자 정보</div><div>가입 정보와 일치</div><div>조사 의견</div><div style="white-space:normal">무형 상품이며 홈페이지에 환불 기준이 없습니다. 보증보험 필요 여부를 확인해 주세요.</div></div></div><div style="flex:1" data-m="4"><div class="h">조사 근거</div><div class="sel"><div>홈페이지 <span class="s">https://sample-shop.example</span><span class="sp"></span><span class="btn">열기</span></div><div>인스타그램 <span class="s">최근 게시물 2026-12-24</span><span class="sp"></span><span class="btn">열기</span></div><div>가입 시 입력한 사용 목적 <span class="s">정기 구독료 결제</span></div></div></div></div>'''
BD = ['12-15 서명','12-16 완료','검토필요','-','-']
def biz(over='', m=None): return detail('F','업종심사',RV+c('업종확인','w')+'보증보험이 필요한지 확인해 주세요.',b('승인','p')+b('보증보험 요청')+b('거절','r'),'계약·서류' if 0 else '기본 정보',biz_body if not over else biz_body.replace('data-m="3"','').replace('data-m="4"',''),BD,over,m,'1 / 5')
P['dt-biz'] = biz(m={'todo':1,'btn':2})
P['dt-insreq'] = biz(pop('보증보험 요청','<div class="row" data-m="1"><div><div class="lb">보증 금액</div><div class="inp">5,000만 원<span class="sp"></span>▾</div></div><div><div class="lb">보증 기간</div><div class="inp">2년<span class="sp"></span>▾</div></div></div><div data-m="2"><div class="lb">판매자 안내</div><div class="ta">정산을 시작하려면 보증보험 가입이 필요합니다. SGI서울보증에서 개인정보 조회에 동의한 뒤 [동의 완료]를 눌러 주세요.</div><div class="help" style="margin-top:4px">알림톡 010-****-0006 · 이메일 sf****@sample.com</div></div><div><div class="lb">메모</div><div class="ta" style="min-height:44px;color:#9ca3af">협의한 내용을 남겨 주세요.</div></div>',b('취소','')+'<span class="btn p" data-m="3">요청하고 안내 발송</span>',cls='two'))
REA = ['취급 제한 업종','서류 허위·위조','판매자 포기','보증보험 가입 불가','기타 (직접 입력)']
def rej(sel, mm=True):
    s = '<div class="sel"%s>' % (' data-m="1"' if mm else '') + ''.join(f'<div class="{"on" if i==sel else ""}"><span class="rd{" y" if i==sel else ""}"></span>{t}</div>' for i, t in enumerate(REA)) + '</div>'
    if sel == 4: s += '<div data-m="2"><div class="inp f">운영 중단 예정으로 결제 사용 계획 없음</div><div class="help" style="text-align:right;margin-top:4px">22 / 100</div></div>'
    return biz(pop('심사 거절','<div class="lb" style="margin:0">정산불가 사유</div>'+s+'<div class="help" data-m="3">사유는 내부에서만 보이며 판매자에게 자동으로 보내지 않습니다.</div>',b('취소','')+'<span class="btn p" style="background:#b91c1c;border-color:#b91c1c" data-m="4">거절</span>',cls='two'))
P['dt-reject'] = rej(0); P['dt-reject-etc'] = rej(4)
ins_body = '''<div class="h">보증보험 진행</div><div class="step" style="padding:0;border:0" data-m="3"><div class="dn">요청<small>12-28 10:05</small></div><div class="on">판매자 동의<small>안내 1회</small></div><div>SGI 신청<small>-</small></div><div>SGI 심사<small>-</small></div><div>가입 확인<small>-</small></div></div><div class="h" style="margin-top:22px">가입 조건</div><div class="kv" data-m="4"><div>구분</div><div>신규</div><div>요청 사유</div><div>업종심사에서 요청</div><div>보증 금액</div><div>5,000만 원</div><div>보증 기간</div><div>2년</div><div>최근 안내</div><div>2026-12-28 10:05 알림톡</div><div>다음 재안내</div><div>2026-12-31 10:00</div></div><div class="h" style="margin-top:22px">이전 보증보험</div><div>-</div>'''
P['dt-ins'] = detail('J','보증보험',WT+c('동의대기','w')+'판매자의 SGI 동의를 기다리고 있습니다.',b('동의 재안내','p')+b('동의 완료 처리')+b('조건 변경'),'보증보험',ins_body,['12-20 서명','12-20 완료','12-28 완료','동의대기','-'],m={'todo':1,'btn':2},pos='3 / 16')
done_body = '''<div class="cols"><div style="flex:1"><div class="h">정산</div><div class="kv" style="grid-template-columns:120px 1fr" data-m="2"><div>정산 여부</div><div>'''+c('정산불가','g')+'''</div><div>정산불가 사유</div><div>기타: 판매자 요청으로 정산 보류</div><div>변경</div><div>담당자A · 2026-12-23 16:20</div><div>정산 계좌</div><div>샘플은행 123-****-18 (판매자T)</div><div>정산 주기</div><div>D+5</div></div></div><div style="flex:1" data-m="3"><div class="h">결제</div><div class="kv" style="grid-template-columns:120px 1fr"><div>최근 30일 매출</div><div>1,120,000원</div><div>보류 정산금</div><div>340,000원</div><div>건당 최대 결제</div><div>220,000원</div><div>보증보험</div><div>500만 원 · 2027-05-02 만료</div></div></div></div>'''
P['dt-done'] = detail('T','심사완료',c('정산불가','g')+'판매자 요청으로 정산을 보류했습니다.',b('정산 변경','p')+b('보증보험 요청')+b('재심사'),'결제·정산',done_body,['05-01 서명','05-01 완료','05-02 완료','05-02 가입','정산불가'],m={'btn':1},pos='7 / 54')
def setp(etc):
    R2 = ['민원 확인','결제 이상 거래','판매자 정보 확인 필요','기타 (직접 입력)']; s = 3 if etc else 0
    return P['dt-done'].replace('data-m="1"','').replace('data-m="2"','').replace('data-m="3"','') + pop('정산 변경','<div class="row" data-m="1"><div class="inp" style="gap:8px"><span class="rd"></span>정산가능</div><div class="inp f" style="gap:8px"><span class="rd y"></span>정산불가</div></div><div data-m="2"><div class="lb">정산불가 사유</div><div class="sel">'+''.join(f'<div class="{"on" if i==s else ""}"><span class="rd{" y" if i==s else ""}"></span>{t}</div>' for i, t in enumerate(R2))+'</div></div>'+('<div data-m="3"><div class="inp f">판매자 요청으로 정산 보류</div><div class="help" style="text-align:right;margin-top:4px">14 / 100</div></div>' if etc else ''),b('취소','')+'<span class="btn p" data-m="4">저장</span>',cls='two')
P['dt-settle'] = setp(False); P['dt-settle-etc'] = setp(True)
memo_body = '''<div class="cols"><div style="flex:1.2"><div class="row" style="margin-bottom:8px" data-m="1"><div class="inp" style="flex:none;width:120px">서류처리<span class="sp"></span>▾</div><div class="inp ph">처리 내용을 입력하세요.</div><span class="btn p" style="flex:none">등록</span></div><div class="sel" data-m="2"><div style="background:#fffbeb">'''+c('주의','r')+'''<span>사업자 통장만 접수 가능</span><span class="sp"></span><span class="s">담당자A · 12-23 11:05 · 상단 고정</span></div><div>'''+c('서류처리','g')+'''<span>통장 예금주 확인 중</span><span class="sp"></span><span class="s">담당자B · 12-28 09:42</span></div><div>'''+c('통화','g')+'''<span>계약서 작성 방법 안내함</span><span class="sp"></span><span class="s">담당자A · 12-22 16:10</span></div></div></div><div style="flex:1" data-m="3"><div class="h">자동 이력</div><div class="tl"><div>서류확인 · 검토필요(판독불가)<div class="s">시스템 · 12-23 10:21</div></div><div>계약서 접수 (유캔싸인)<div class="s">시스템 · 12-23 10:20</div></div><div>계약서 재안내 알림톡 발송<div class="s">시스템 · 12-22 09:00</div></div><div>계약서 이메일 발송<div class="s">시스템 · 12-18 14:02</div></div><div>가입<div class="s">판매자 · 12-18 14:01</div></div></div></div></div>'''
P['dt-memo'] = detail('A','서류확인',RV+c('판독불가','w')+'통장 사본의 예금주를 읽지 못했습니다.',b('검토 완료','p')+b('파일재요청')+b('계약서 재발송')+b('판매자 변경',''),'메모·이력',memo_body,['12-18 서명','확인 1건','-','-','-'])
clean = lambda h: __import__('re').sub(r' data-m="\d+"', '', h)
P['dt-resend'] = clean(P['dt-sign']) + pop('계약서 재발송','<div data-m="1"><div class="lb">받는 이메일</div><div class="inp f">sv****@sample.com</div><div class="help" style="margin-top:4px">수정하면 판매자 정보의 이메일도 함께 바뀝니다.</div></div><div data-m="2"><div class="lb">함께 보내기</div><div class="sel"><div><span class="ck y">✓</span>알림톡 010-****-0019</div></div></div>',b('취소','')+'<span class="btn p" data-m="3">재발송</span>',cls='two')
# ── 계약서 수동등록
def reg(seller, mode):
    top = '<div data-m="1"><div class="lb">판매자 찾기</div>' + ('<div class="inp f">판매자V</div><div class="sel" style="margin-top:6px"><div class="on"><span class="rd y"></span><b>판매자V</b><span class="s">sample19 · 123-45-***19 · 010-****-0019 · 서명대기</span></div></div>' if seller else '<div class="inp ph">상호, 아이디, 전화번호, 등록번호</div><div style="margin-top:8px;display:flex;gap:8px;align-items:center"><span class="ck y">✓</span>판매자를 찾을 수 없음 (나중에 지정)</div>') + '</div>'
    src = '<div data-m="2"><div class="lb">접수 경로</div><div class="grp">' + ''.join(f'<span style="display:inline-flex;gap:6px;align-items:center;margin-right:18px"><span class="rd{" y" if x==mode else ""}"></span>{x}</span>' for x in ['유캔싸인','메일','우편']) + '</div></div>'
    kind = '<div data-m="3"><div class="lb">서류 구분</div><div class="grp"><span style="display:inline-flex;gap:6px;align-items:center;margin-right:18px"><span class="rd y"></span>계약서 전체</span><span style="display:inline-flex;gap:6px;align-items:center"><span class="rd"></span>추가 서류</span></div></div>'
    up = '<div data-m="4"><div class="lb">파일</div><div class="up"><span>파일을 끌어 놓거나 선택하세요<div class="help">PDF, JPG, PNG</div></span><span class="btn">파일 선택</span></div><div class="sel" style="margin-top:8px"><div>계약서_스캔.pdf <span class="s">4.2MB</span><span class="sp"></span>✕</div><div>통장사본.jpg <span class="s">1.1MB</span><span class="sp"></span>✕</div></div></div>'
    return clean(lst('서명대기',KS)) + pop('계약서 수동등록', top+src+kind+up, b('취소','')+'<span class="btn p" data-m="5">등록</span>', 600)
P['reg-main'] = reg(True,'우편'); P['reg-unknown'] = reg(False,'메일')
P['reg-link'] = clean(lst('서류확인',KD,extra=UNL)) + pop('판매자 지정','<div class="cols" style="height:auto"><div style="width:330px;flex:none" data-m="1"><div class="lb">판매자미확인 계약서 3건</div><div class="sel"><div class="on"><b>메일</b><span class="s">so****@sample.com · 12-28 08:51</span></div><div><b>유캔싸인</b><span class="s">010-****-0033 · 12-27 19:12</span></div><div><b>우편</b><span class="s">12-27 14:30 등록</span></div></div></div><div style="flex:1"><div data-m="2"><div class="lb">계약서에서 읽은 정보</div><div class="kv" style="grid-template-columns:90px 1fr 90px 1fr"><div>상호</div><div>판매자O 상호</div><div>대표자</div><div>장*희</div><div>등록번호</div><div>123-45-***31</div><div>연락처</div><div>010-****-0031</div></div></div><div style="margin-top:14px" data-m="3"><div class="lb">일치하는 판매자 후보</div><div class="sel"><div class="on"><span class="rd y"></span><b>판매자O</b><span class="s">sample31 · 등록번호 일치 · 대표자 일치</span></div><div><span class="rd"></span><b>판매자Y</b><span class="s">sample32 · 대표자 일치</span></div></div><div class="inp ph" style="margin-top:8px">다른 판매자 검색</div></div></div></div>','<span class="btn" data-m="4">가입하지 않은 판매자</span><span class="sp"></span>'+b('취소','')+'<span class="btn p" data-m="5">지정</span>',900)
P['reg-unlink'] = clean(P['dt-doc']) + pop('판매자 변경','<div data-m="1">이 계약서를 <b>판매자A</b>에서 다른 판매자로 옮깁니다.</div><div data-m="2"><div class="lb">변경할 판매자</div><div class="inp ph">상호, 아이디, 전화번호, 등록번호</div><div style="margin-top:8px;display:flex;gap:8px;align-items:center"><span class="ck"></span>판매자를 찾을 수 없음 (나중에 지정)</div></div>',b('취소','')+'<span class="btn p" data-m="3">변경</span>',cls='two')
# ── 서류 재접수
P['re-req'] = clean(P['dt-doc']) + pop('파일재요청','<div data-m="1"><div class="lb">다시 받을 파일</div><div class="sel"><div><span class="ck"></span>사업자등록증</div><div><span class="ck"></span>신분증</div><div class="on"><span class="ck y">✓</span>통장 사본<span class="sp"></span><span class="btn">예금주가 보이지 않음 ▾</span></div><div><span class="ck"></span>추가 서류<span class="sp"></span><span class="s">서류 이름 직접 입력</span></div></div></div><div data-m="2"><div class="lb">판매자 안내</div><div class="ta">제출하신 통장 사본에서 예금주를 확인할 수 없습니다. 예금주가 보이도록 다시 찍어 아래 링크에 올려 주세요.</div></div><div data-m="3" class="help">알림톡 010-****-0001 · 이메일 sa****@sample.com</div>',b('취소','')+'<span class="btn p" data-m="4">요청 보내기</span>',cls='two')
def filehist(new):
    r = ('<div class="on"><b>통장 사본 2차</b>'+(c('정보불일치','o') if new else '')+'<span class="sp"></span><span class="s">판매자 제출 · 12-28 11:32</span></div>' if new else '') + f'<div><b>통장 사본 1차</b>{c("판독불가","g")}<span class="sp"></span><span class="s">유캔싸인 · 12-23 10:20</span><span class="btn">보기</span></div>'
    return '<div class="sel">'+r+'</div>'
P['re-wait'] = detail('N','서류확인',WT+c('파일재요청','w')+'통장 사본을 다시 받는 중입니다.',b('다시 안내','p')+b('요청 취소')+b('계약서 수동등록'),'계약·서류','<div class="h">파일재요청</div><div class="kv" data-m="3"><div>요청 파일</div><div>통장 사본</div><div>사유</div><div>예금주가 보이지 않음</div><div>요청</div><div>담당자B · 12-27 11:10</div><div>안내 횟수</div><div>1회</div><div>링크 열람</div><div>12-27 13:05</div><div>다음 재안내</div><div>12-28 11:10</div></div><div class="h" style="margin-top:22px">제출 파일 이력</div><div data-m="4">'+filehist(False)+'</div>',['12-20 서명','파일재요청','-','-','-'],m={'todo':1,'btn':2},pos='2 / 11')
P['re-back'] = detail('N','서류확인',RV+c('정보불일치','w')+'다시 받은 통장 사본의 예금주가 가입 정보와 다릅니다.',b('검토 완료','p')+b('파일재요청')+b('계약서 재발송')+b('판매자 변경',''),'계약·서류','<div class="cols"><div style="width:500px;flex:none"><div class="doc"><div class="paper"><b style="font-size:16px">통장 사본 2차</b><br>은행 &nbsp; 샘플은행<br>계좌번호 &nbsp; 123-****-****13<br><span class="hl">예금주 &nbsp; 배*린</span></div></div></div><div style="flex:1"><div class="h">제출 파일 이력</div><div data-m="2">'+filehist(True)+'</div><div class="h" style="margin-top:20px">대조 결과</div><div data-m="3">'+cmp([("은행","샘플은행","샘플은행",G),("계좌번호","123-****-****13","123-****-****13",G),("예금주","판매자N","배*린",c("정보불일치","o"))])+'</div></div></div>',['12-20 서명','재접수','-','-','-'],m={'todo':1},pos='1 / 9')
MB = {}
def mob(inner): return f'<div class="mt">페이앱</div><div class="m">{inner}</div>'
MB['mb-file'] = mob('<h1>서류를 다시 올려 주세요</h1><div data-m="1">판매자N 님의 정산을 시작하려면 아래 서류가 필요합니다. 계약서에 다시 서명하지 않아도 됩니다.</div><div class="card" data-m="2"><b>통장 사본</b><div style="color:#b45309;margin-top:4px">예금주가 보이지 않습니다. 예금주가 보이도록 다시 찍어 주세요.</div><div style="display:flex;gap:8px;margin-top:12px"><span class="btn" style="flex:1;height:44px">사진 찍기</span><span class="btn" style="flex:1;height:44px">파일 선택</span></div><div class="sel" style="margin-top:10px"><div>통장사본_2.jpg<span class="sp"></span>✕</div></div></div><div class="big" data-m="3">제출하기</div><div style="text-align:center;margin-top:16px;color:#2563eb" data-m="4">팬톡으로 문의하기</div>')
MB['mb-done'] = mob('<div style="text-align:center;padding-top:110px"><div style="font-size:44px;color:#047857">✓</div><h1 data-m="1">제출되었습니다</h1><div data-m="2">서류를 확인한 뒤 결과를 알림톡으로 알려드리겠습니다.</div><div class="card" style="text-align:left">통장 사본<div class="s">2026-12-28 11:32 제출</div></div></div>')
MB['mb-expired'] = mob('<div style="text-align:center;padding-top:120px"><h1 data-m="1">사용할 수 없는 링크입니다</h1><div>기한이 지났거나 이미 제출이 끝난 요청입니다.</div><div class="big" data-m="2">팬톡으로 문의하기</div></div>')
JS = "()=>{const o={};document.querySelectorAll('[data-m]').forEach(e=>{const r=e.getBoundingClientRect(),n=e.dataset.m,a=o[n]||[1e9,1e9,0,0];o[n]=[Math.min(a[0],r.left),Math.min(a[1],r.top),Math.max(a[2],r.right),Math.max(a[3],r.bottom)]});const ov=[];document.querySelectorAll('td,small,.btn,.pill,.kv>*,.body,.modal,.pop').forEach(e=>{if(e.scrollWidth>e.clientWidth+1||((e.className+'').match(/body|modal/)&&e.scrollHeight>e.clientHeight+1))ov.push((e.className||e.tagName)+':'+e.innerText.slice(0,30))});return [o,ov]}"
def main():
    marks = {}
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        for group, vw, vh, sc in ((P, 1560, 790, 1.25), (MB, 390, 720, 2)):
            pg = br.new_context(viewport={'width':vw,'height':vh}, device_scale_factor=sc).new_page()
            for k, h in group.items():
                pg.set_content(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{h}</body>')
                o, ov = pg.evaluate(JS)
                if ov: print(k, 'OVERFLOW', ov[:6])
                Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(OUT / f'{k}.webp', quality=82, method=5)
                rd = lambda v: round(max(0, min(100, v)), 2)
                marks[k] = [dict(n=int(n), x=rd(a[0]/vw*100), y=rd(a[1]/vh*100), w=rd((a[2]-a[0])/vw*100), h=rd((a[3]-a[1])/vh*100)) for n, a in sorted(o.items(), key=lambda t:int(t[0]))]
        br.close()
    (HERE / 'marks.json').write_text(json.dumps(marks, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(marks), '장', sum(f.stat().st_size for f in OUT.glob('*.webp'))//1024, 'KB')
if __name__ == '__main__': main()
