# 자원봉사센터 전환 길잡이

민간중심 자원봉사센터 전환 표준 가이드북을 주제·유형별로 찾아볼 수 있는 정적 웹사이트입니다.
2026년 12월 14일 이관본(가이드북 186장)을 기준으로 합니다.

- 공개 주소(GitHub Pages): https://nvc1365.github.io/vc-transition/

## 구성

저장소 루트가 그대로 웹사이트입니다. 이관 패키지의 `dist` 폴더 내용을 루트에 두었습니다.

| 경로 | 설명 |
| --- | --- |
| `index.html` | 진입 페이지, 메뉴, 발간 정보 |
| `style.css` | 스타일 |
| `app.js` | 검색, 유형 길찾기, 통합 문서, 다운로드 연결 |
| `content.json` | 가이드북 186장 본문·표·검색용 텍스트 |
| `guidebook.pptx` | 가이드북 PPT 원본 |
| `downloads/` | 한글 서식 16종과 묶음 ZIP |
| `icon.svg` | 파비콘 |
| `maintenance/` | 이관 안내서, 점검 스크립트, 체크섬 등 유지관리용 자료 (웹 화면에는 쓰이지 않음) |

자료 수정 방법은 `maintenance/README.md`를 참고하세요. `maintenance/scripts/check-site.cjs`는 이관 패키지의 `dist/` 폴더 구조를 기준으로 작성되어 있습니다.

## GitHub Pages 설정

**Settings → Pages → Build and deployment**에서 Source를 `Deploy from a branch`로, 브랜치를 이 브랜치의 `/ (root)`로 지정합니다.

## 로컬에서 보기

`index.html`을 더블클릭하면 본문(`content.json`)이 불러와지지 않습니다. 웹서버로 확인하세요.

```bash
python3 -m http.server 8000
```
