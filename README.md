# economydev-search-hub

네이버 블로그 **개발자의 경제노트(economydev)** 공개 글 967개를 네이버에서 직접 수집해 실제 카테고리별로 연결하는 Google 검색용 정적 허브입니다.

## 데이터 기준

- 출처: `https://blog.naver.com/economydev`
- 네이버 공개 글: 967개
- 네이버 실제 카테고리: 14개
- 네이버 원문 복제: 없음

## 배포 전 한 번 실행

GitHub 사용자명이 `myname`이라면:

```bash
./configure.sh myname
```

내부적으로 다음 주소에 맞춰 canonical, sitemap, robots를 생성합니다.

```text
https://myname.github.io/economydev-search-hub/
```

저장소 이름을 바꿀 경우 다음 명령을 직접 사용하세요.

```bash
python3 build.py --base-url https://myname.github.io/실제저장소이름/
```

## GitHub Pages 업로드

1. GitHub에서 public 저장소 `economydev-search-hub` 생성
2. 이 폴더의 파일 전체를 업로드
3. **Settings → Pages**
4. Source: **Deploy from a branch**
5. Branch: `main`, Folder: `/docs`
6. Save

## Google Search Console

배포 후 실제 Pages 주소를 URL-prefix 속성으로 등록합니다.

```text
https://GITHUB_USERNAME.github.io/economydev-search-hub/
```

사이트맵:

```text
https://GITHUB_USERNAME.github.io/economydev-search-hub/sitemap.xml
```

우선 색인 요청 대상:

- 홈
- `latest.html`
- `topics/market.html`
- `topics/stocks.html`
- `topics/etf-funds.html`

## 로컬 확인

```bash
python3 build.py --base-url http://127.0.0.1:8767/
python3 -m http.server 8767 --directory docs
```

## 구성

- `data/naver-posts.json`: 네이버에서 직접 수집한 전체 공개 글 데이터
- `build.py`: 카테고리·페이지·사이트맵 생성기
- `docs/`: GitHub Pages 배포 결과
- `configure.sh`: GitHub 사용자명 적용 도구

## 주의

GitHub Pages와 Search Console 제출은 Google 색인을 보장하지 않습니다. 이 사이트는 Google이 네이버 개별 글 URL을 발견할 수 있는 공개 탐색 경로와 독립적인 카테고리 가이드를 제공합니다.
