# thumb_c — 실사 썸네일(C 디자인)·정보 카드 생성기

찌야 블로그에서 만든 생성기를 새로운뷰티에도 쓰게 옮겨 둔 것 (은지 님 2026-12-27 결정: 새로운뷰티 블로그 전체 + 당근 소식 이미지에 적용. 썸네일 = thumb_c.py C 디자인, 본문 정보 카드 = card_overlay.py B 스타일).

- `thumb_c.py spec.json` — 썸네일 1080×1080 (실사 사진 + 아래 띠 + 3줄 문구 + 캐릭터)
- `card_overlay.py spec.json` — **새로운뷰티 본문 정보 카드(B 스타일, 은지 님 2026-12-27 결정)** 1080×1350: 실사 사진 꽉 채움 + 왼쪽 위 노란 막대 머리말 + 흰 큰 제목(그림자) + 아래 검은 그라데이션 위 `rows`/`checks`/`body` + 노란 알약 `cta`. 캐릭터 없음. `focus`(0~1)로 사진 세로 자르기 위치.
- `card_photo.py spec.json` — 찌야용 정보 카드(흰/남색 패널 + 캐릭터). 새로운뷰티에서는 쓰지 않아요.
- 새로운뷰티는 spec에 `"brand": "brand_newbeauty.json"` (차콜 #242424 · 소프트 화이트 #FAFAF7 · 옐로우 #F2CB45, 흰 패널 고정 알파 200 이상, 사진 색 원본 그대로)
- `pose`에는 캐릭터 PNG의 **파일 경로**를 바로 넣어도 돼요 (비포에프터\치비캐릭터 에서 스테이징한 파일). 경로가 아니면 `chars_dir/<pose>.png`.
- 썸네일 흰 띠는 반투명 72% + 띠 뒤 사진만 살짝 흐림(`thumb_band_alpha`, spec에서 `band_alpha`·`band_blur`로 조정). 은지 님 2026-12-27 "배경이 잘려서 답답하지 않되 가독성은 좋게".
- 이 폴더는 실행 전용. 고칠 때는 은지 님 확인 후.

썸네일 spec 예:
```json
{"brand":"brand_newbeauty.json","photo":"사진.jpg","out":"thumb.jpg",
 "keyword":"어깨 비대칭","line2":"사진마다 한쪽이 처진다면","hook":"가방 메는 쪽부터",
 "pose":"/path/치비캐릭터/KakaoTalk_..._09.png","note":"새로운뷰티 · 인천 연수구"}
```
카드 spec 예: `{"brand":"brand_newbeauty.json","cards":[{"photo":..,"out":..,"badge":..,"title":[..],"rows":[[..,..]],"body":[..],"cta":..,"pose":..,"note":..}, {"checks":[..5~7개..], ...}]}`
