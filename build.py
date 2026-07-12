#!/usr/bin/env python3
import argparse, html, json, math, re, shutil
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'data/naver-posts.json').read_text(encoding='utf-8'))
OUT=ROOT/'docs'; PAGE_SIZE=50
SLUGS={'시장분석':'market','종목리서치':'stocks','개발자 재태크':'developer-finance','ETF / 펀드':'etf-funds','재미로 보는 경제':'economy-stories','정책':'policy','비트코인':'bitcoin','데이터로 보는 경제':'data-economy','코드로 보는 재태크':'code-finance','아이 재태크':'kids-finance','경제뉴스':'economy-news','잡담':'notes','부모님':'parents','우리가족맛집':'family-food'}
GUIDES={
'시장분석':('금리·환율·대출·연금·시장 수급을 숫자와 제도 변화로 분석합니다.',['기준 시점이 같은 숫자인지 확인','전망과 확정된 정책을 분리','개인 자산에 미치는 실제 영향 계산']),
'종목리서치':('국내외 기업의 공시·실적·수급·밸류에이션을 개인투자자 관점에서 읽습니다.',['뉴스보다 공시 원문 확인','실적 성장과 기대감 구분','호재의 주가 반영 여부 점검']),
'개발자 재태크':('개발자의 실제 경험을 바탕으로 계좌·절세·투자 원칙을 정리합니다.',['세후 수익률로 비교','계좌별 제약 조건 확인','장기 운용의 비용과 편의성 점검']),
'ETF / 펀드':('ETF·펀드의 구성 종목, 보수, 추적 방식과 장기 보유 위험을 분석합니다.',['총보수와 추적오차 확인','레버리지 일간 재설정 이해','상품명보다 실제 편입 종목 확인']),
'재미로 보는 경제':('일상과 화제 속 돈의 구조를 숫자로 풀어보는 경제 이야기입니다.',['자극적인 숫자의 전제 확인','세금과 비용을 뺀 실수령액 계산','개인 사례를 일반화하지 않기']),
'정책':('지원금·세금·교통·생활 정책을 대상 조건과 시행일 중심으로 정리합니다.',['시행일과 신청 기한 확인','대상·제외 조건 구분','공식 기관 원문 교차확인']),
'비트코인':('비트코인과 크립토 시장을 수급·제도·리스크 중심으로 분석합니다.',['현물과 파생 수급 구분','거래소·규제 위험 확인','과도한 레버리지 경계']),
'데이터로 보는 경제':('소득·자산·소비 데이터를 기준과 분포까지 함께 읽습니다.',['평균과 중앙값 구분','표본과 조사 시점 확인','분위별 격차를 함께 비교']),
'코드로 보는 재태크':('데이터와 코드로 투자 가설을 검증하고 백테스트의 함정을 살펴봅니다.',['미래 데이터 사용 여부 확인','거래비용 반영','과최적화와 표본 편향 경계']),
'아이 재태크':('아이 통장·적금·장기 투자에서 부모가 확인할 조건을 정리합니다.',['우대금리 조건 확인','증여·세금 기준 점검','장기 유지 가능한 방식 선택']),
'경제뉴스':('주요 경제 뉴스를 투자자와 가계 관점에서 다시 해석합니다.',['사실과 해석 구분','원문과 발표일 확인','숫자의 비교 기준 점검']),
'잡담':('개발과 투자 생활에서 얻은 생각과 경험을 기록합니다.',['경험과 일반 원칙 구분','맥락과 시점 확인','관련 심층 분석 함께 읽기']),
'부모님':('부모님 세대의 노후·의료·돌봄 비용과 선택지를 살펴봅니다.',['실제 부담금 확인','공적 지원 조건 점검','가족 현금흐름 함께 계산']),
'우리가족맛집':('가족과 직접 방문한 장소와 식사 경험을 기록합니다.',['방문 시점 확인','가격·메뉴 변동 가능성 고려','최신 영업 정보 재확인'])}

def esc(x): return html.escape(str(x),quote=True)
def write(name,text):
 p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text,encoding='utf-8')
def page(title,desc,canonical,body,base,jsonld=None,robots='index,follow,max-image-preview:large'):
 ld=''
 if jsonld: ld='<script type="application/ld+json">'+json.dumps(jsonld,ensure_ascii=False).replace('</','<\\/')+'</script>'
 return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="{esc(robots)}"><link rel="canonical" href="{esc(canonical)}"><meta property="og:type" content="website"><meta property="og:site_name" content="개발자의 경제노트 검색 가이드"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{esc(canonical)}"><link rel="stylesheet" href="{esc(urljoin(base,'assets/style.css'))}">{ld}</head><body><header><div class="wrap nav"><a class="brand" href="{esc(base)}">개발자의 경제노트</a><nav><a href="{esc(urljoin(base,'latest.html'))}">최신 글</a><a href="{esc(urljoin(base,'about.html'))}">소개</a></nav></div></header><main class="wrap">{body}</main><footer><div class="wrap">공개 글 {DATA['totalCollected']}개를 네이버 블로그에서 직접 분류했습니다. · <a href="https://blog.naver.com/economydev">네이버 원문</a></div></footer></body></html>'''
def card(p):
 return f'''<article class="post-card"><div class="meta">{esc(p['categoryName'])} · {esc(p['dateLabel'])}</div><h3><a href="{esc(p['url'])}" rel="noopener">{esc(p['title'])}</a></h3><p>개발자의 경제노트에서 공시·숫자·투자자 관점으로 정리한 네이버 원문입니다.</p><a class="read" href="{esc(p['url'])}" rel="noopener">네이버 원문 읽기 →</a></article>'''
def cat_path(slug,n): return f'topics/{slug}.html' if n==1 else f'topics/{slug}-{n}.html'
def build(base):
 base=base.rstrip('/')+'/'
 if OUT.exists(): shutil.rmtree(OUT)
 OUT.mkdir(exist_ok=True); grouped=defaultdict(list)
 for p in DATA['posts']: grouped[p['categoryName']].append(p)
 sitemap=[base,urljoin(base,'latest.html'),urljoin(base,'about.html')]; category_cards=[]
 ordered=sorted(grouped,key=lambda x:(-len(grouped[x]),x))
 for name in ordered:
  posts=grouped[name]; slug=SLUGS.get(name,re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-') or 'category'); intro,points=GUIDES.get(name,(f'{name} 카테고리의 공개 글을 최신순으로 정리합니다.',['발행 시점 확인','원문에서 근거 확인','관련 글과 함께 비교']))
  pages=math.ceil(len(posts)/PAGE_SIZE); category_cards.append(f'''<a class="topic-card" href="{esc(urljoin(base,cat_path(slug,1)))}"><span>{esc(name)}</span><strong>{len(posts)}개</strong><p>{esc(intro)}</p></a>''')
  for n in range(1,pages+1):
   chunk=posts[(n-1)*PAGE_SIZE:n*PAGE_SIZE]; target=cat_path(slug,n); canonical=urljoin(base,target); indexed=len(posts)>=5
   nav=''.join(f'<a class="page-link" href="{esc(urljoin(base,cat_path(slug,i)))}">{i}</a>' for i in range(1,pages+1)) if pages>1 else ''
   body=f'''<section class="hero small"><p class="eyebrow">네이버 실제 카테고리</p><h1>{esc(name)}</h1><p>{esc(intro)}</p></section><section class="guide"><h2>읽을 때 확인할 것</h2><ul>{''.join('<li>'+esc(x)+'</li>' for x in points)}</ul></section><section><div class="section-head"><h2>공개 글</h2><span>{len(posts)}개 중 {(n-1)*PAGE_SIZE+1}–{min(n*PAGE_SIZE,len(posts))}</span></div><div class="post-grid">{''.join(card(x) for x in chunk)}</div><div class="pagination">{nav}</div></section>'''
   items=[{'@type':'ListItem','position':(n-1)*PAGE_SIZE+i+1,'name':p['title'],'url':p['url']} for i,p in enumerate(chunk)]
   ld={'@context':'https://schema.org','@type':'CollectionPage','name':f'{name} 글 모음','url':canonical,'mainEntity':{'@type':'ItemList','itemListElement':items}}
   robots='index,follow,max-image-preview:large' if indexed else 'noindex,follow'
   write(target,page(f'{name} 글 모음 {n}/{pages} | 개발자의 경제노트',f'{intro} 네이버 공개 글 {len(posts)}개를 최신순으로 확인하세요.',canonical,body,base,ld,robots))
   if indexed: sitemap.append(canonical)
 latest=DATA['posts'][:100]; latest_body=f'''<section class="hero small"><p class="eyebrow">네이버 직접 수집</p><h1>최신 투자·경제 분석</h1><p>개발자의 경제노트 최신 공개 글 100개를 네이버 발행순으로 정리했습니다.</p></section><div class="post-grid">{''.join(card(x) for x in latest)}</div>'''
 write('latest.html',page('최신 투자·경제 분석 | 개발자의 경제노트','네이버 개발자의 경제노트에 최근 발행된 주식·ETF·연금·생활경제 분석 100개입니다.',urljoin(base,'latest.html'),latest_body,base))
 hero='''<section class="hero"><p class="eyebrow">네이버 공개 글 967개 직접 분류</p><h1>경제 뉴스를<br><em>판단 기준</em>으로 바꿉니다</h1><p>개발자의 경제노트 실제 네이버 카테고리와 전체 공개 글을 바탕으로 만든 Google 검색용 가이드입니다.</p><div class="actions"><a class="primary" href="latest.html">최신 분석 보기</a><a class="secondary" href="https://blog.naver.com/economydev">네이버 블로그</a></div></section>'''
 body=hero+f'''<section><div class="section-head"><h2>네이버 실제 카테고리</h2><span>{len(grouped)}개</span></div><div class="topic-grid">{''.join(category_cards)}</div></section><section><div class="section-head"><h2>최근 분석</h2><a href="latest.html">100개 전체 보기</a></div><div class="post-grid">{''.join(card(x) for x in DATA['posts'][:8])}</div></section>'''
 ld={'@context':'https://schema.org','@type':'WebSite','name':'개발자의 경제노트 검색 가이드','url':base,'sameAs':['https://blog.naver.com/economydev']}
 write('index.html',page('개발자의 경제노트 | 주식·ETF·연금·경제 분석','네이버 개발자의 경제노트 공개 글 967개를 실제 카테고리별로 정리한 Google 검색 가이드입니다.',base,body,base,ld))
 about=f'''<section class="hero small"><p class="eyebrow">About</p><h1>개발자의 경제노트</h1><p>반도체·AI·국내주식·ETF·연금·생활경제를 공시와 숫자로 분석합니다. 이 검색 가이드는 네이버 블로그 공개 글 {DATA['totalCollected']}개를 직접 수집해 구성했습니다.</p></section><section class="guide"><h2>작성·분류 원칙</h2><ul><li>네이버의 실제 카테고리명과 발행순을 유지합니다.</li><li>원문을 복제하지 않고 제목·분류·직접 링크만 제공합니다.</li><li>매수·매도 단정보다 확인할 숫자와 판단 기준을 우선합니다.</li></ul></section>'''
 write('about.html',page('소개 | 개발자의 경제노트','네이버 공개 글을 직접 분류한 개발자의 경제노트 Google 검색 가이드와 작성 원칙입니다.',urljoin(base,'about.html'),about,base))
 write('assets/style.css',(ROOT/'assets/style.css').read_text(encoding='utf-8')); write('.nojekyll',''); write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {urljoin(base,"sitemap.xml")}\n')
 now=datetime.now(timezone.utc).date().isoformat(); urls=''.join(f'<url><loc>{esc(x)}</loc><lastmod>{now}</lastmod></url>' for x in sitemap); write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>')
 write('404.html',page('페이지를 찾을 수 없습니다','요청한 페이지가 없습니다. 개발자의 경제노트 검색 가이드 홈에서 관련 분석을 찾아보세요.',urljoin(base,'404.html'),f'<section class="hero small"><h1>페이지를 찾을 수 없습니다</h1><p><a href="{esc(base)}">홈으로 돌아가기</a></p></section>',base,robots='noindex,follow'))
 print(json.dumps({'posts':len(DATA['posts']),'categories':{k:len(v) for k,v in grouped.items()},'htmlPages':len(list(OUT.rglob('*.html'))),'sitemapUrls':len(sitemap)},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--base-url',default='https://YOUR_GITHUB_USERNAME.github.io/economydev-search-hub/'); a=ap.parse_args(); build(a.base_url)
