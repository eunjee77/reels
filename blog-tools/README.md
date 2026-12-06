# 새로운뷰티 블로그 이미지 도구

- `blogimg.py` : 브랜드 색(#FAFAF7 / #242424 / #E8E8E5 / #F2CB45)으로 썸네일·체크리스트 카드(1080×1080)를 만든다. 캐릭터는 `CHAR_DIR`(기본: 비포에프터\치비캐릭터 를 stage 한 경로)의 투명 PNG.
- 만든 이미지는 `blog-img/<날짜_주제>/` 에 올리고 `https://raw.githubusercontent.com/eunjee77/reels/main/blog-img/...` 주소를 업리카 media_from_url 로 넘긴다.
- `blog-img/` 안 파일은 매주 일요일 정리 작업이 7일 지난 것을 지운다.
