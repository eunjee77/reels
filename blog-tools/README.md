# 새로운뷰티 블로그 이미지 도구

- `blogimg.py` : 브랜드 색(#FAFAF7 / #242424 / #E8E8E5 / #F2CB45)으로 썸네일·체크리스트 카드(1080×1080)를 만든다. 캐릭터는 `CHAR_DIR`(기본: 비포에프터\치비캐릭터 를 stage 한 경로)의 투명 PNG.
- 만든 이미지는 `blog-img/<날짜_주제>/` 에 올리고 `https://raw.githubusercontent.com/eunjee77/reels/main/blog-img/...` 주소를 업리카 media_from_url 로 넘긴다.
- `blog-img/` 안 파일은 매주 일요일 정리 작업이 7일 지난 것을 지운다.

## 카드 종류 (spec.json 의 type)
- `thumb` : title(2줄), banner, char, (선택) prop — 썸네일
- `checklist` : hi, rest, items(3개), char — 자가진단·체크 카드
- `compare` : title, left{char,label}, right{char,label}, good("left"/"right") — 바른 자세 vs 나쁜 자세 O/X 비교
- `icons3` : title, (선택) banner, items[{icon,cap}]×3, (선택) char — 원인·습관 3가지 아이콘 카드
- `scene` : bg(배경 있는 그림), title, (선택) banner, char, (선택) side — 배경 그림 위에 제목 상자 + 캐릭터 합성
- 배경이 있는 그림은 assets.json 의 backgrounds — 단독 소품으로 쓰지 말고 scene 배경으로 씀
- 캐릭터·소품 설명은 `assets.json` (파일 이름이 ChatGPT 날짜로 된 것도 여기서 무슨 포즈인지 확인)

## 캐릭터 방향
- assets.json 의 facing(바라보는 방향)에 따라 checklist·scene·thumb(+prop)는 캐릭터가 내용 쪽을 보도록 자동 배치. 소품 없는 썸네일은 가운데. 캐릭터 좌우 반전 금지(명찰 글씨). 새 포즈는 직접 보고 spec 에 side 지정.

## 제목 글씨 (2026-12-19, ChatGPT 썸네일 기준)
- 글꼴: fonts/Pretendard-Black.otf (OFL, 상업 사용 가능) — 가로 1.22배로 넓적하게
- 자간 -0.01em(거의 붙게), 행간 1.12em(좁게), 제목 최대 폭 980px(좌우 50px)
- 배너도 제목과 같은 크기·같은 글씨(배너 글이 길면 배너만 살짝 작게), 알약 모양 둥근 노란 상자
- 썸네일 제목은 위 40px부터, 최대 166px
