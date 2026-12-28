# 우마무스메 육성 쥬얼 체크 — 자동 공지 확인 버전

## 기능
- 레이스 보상 버튼과 쥬얼 직접 입력
- 2배 이벤트 기간 자동 적용, 먼슬리 우마 수동 설정
- 100 / 200 / 300 쥬얼 한도 자동 계산
- 획득 기록은 방문자 브라우저에만 저장
- GitHub Actions가 6시간마다 공개 공식 카카오톡 채널 공지를 확인

## 개인정보 설계
- 카카오/다음 로그인 없음
- 비밀번호, 인증번호, 쿠키, 계정 토큰을 요구하거나 저장하지 않음
- 쥬얼 기록은 브라우저 localStorage에 저장하며 서버로 전송하지 않음
- 공지 확인 실패 시 자동 적용을 중지하고 수동 적용 가능
- GitHub 계정과 GitHub Pages/Actions에는 GitHub 자체 서비스 정책 및 접속 로그가 적용됨

## GitHub Pages 배포
1. GitHub에서 새 Public repository를 만듭니다. 예: `uma-jewel-checker`
2. 이 폴더 안의 파일 전체를 저장소 루트에 업로드합니다. `.github/workflows/` 폴더도 포함해야 합니다.
3. 저장소 Settings → Pages → Build and deployment → Source에서 GitHub Actions를 선택합니다.
4. Actions 탭에서 `Update campaign notice and publish site`를 수동 실행합니다.
5. 완료 후 Settings → Pages에 표시되는 사이트 주소로 접속합니다.

## 자동 확인의 한계
공식 카페는 외부 자동 접근을 제한할 수 있어, 같은 운영사의 공개 공식 카카오톡 채널 게시물을 공지 미러로 확인하도록 구성했습니다. 공개 게시물 구조가 바뀌거나 접근이 제한되면 자동 확인이 실패할 수 있습니다. 이 경우 자동 이벤트를 임의로 켜지 않고 화면에 `자동 확인 실패`를 표시합니다.
- 공식 카카오톡 채널: https://pf.kakao.com/_DzxjIb/posts
- 현재 확인된 캠페인 공지: https://pf.kakao.com/_DzxjIb/contents/posts/115369956
- 공식 카페: https://cafe.daum.net/umamusume-kor
