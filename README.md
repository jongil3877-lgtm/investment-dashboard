# Investment Macro Terminal

한국어 개인 투자 매크로 대시보드. 공개 데이터만 게시합니다.

## 최초 배포
1. Repository > Settings > Pages > Build and deployment > Source: **GitHub Actions**.
2. Actions > Macro data and Pages > Run workflow > main > Run workflow.
3. 성공 후 Settings > Pages에서 실제 공개 URL을 확인합니다.

## 업데이트
매시 17분, 47분 UTC 및 수동 실행/코드 push 시. GitHub 스케줄은 지연되거나 비활성화될 수 있습니다. FRED 공개 CSV를 이용해 API 키 없이 20개 시리즈를 수집하도록 구현했습니다. 공개 게시 전 해당 시리즈의 이용 조건을 확인하세요. 지표는 관측일/수집 시각을 따로 표시하며 실패 시 마지막 수집값과 오류 상태를 표시합니다. 첫 실행에 실패하면 빈 값으로 표시합니다. 공개 저장소에 개인 자산이나 API 키를 기록하지 마세요.

- CPI/PCE/소비/산업생산: 전년 동월비 계산
- GDP: 분기 연율; 고용: 전월 천 명 변화
- 금리: 목표범위, 국채 일별 금리, SEP 중간값(시장 선물 경로가 아님)
- 발언: 연준 이사회 RSS, 자동 매파/비둘기파 판정 및 한국어 AI 요약은 아직 미구현
- FOMC 일정: 2026년 11월 18일 연준 공식 캘린더 기준 2028년 1월까지. 일정 변경 시 수정 필요.
- FedWatch: CME 공식 페이지 링크 및 사용자 수동 입력(브라우저 로컬 저장). API 라이선스/인증과 정확한 응답 스키마 확인 전 자동 연결하지 않음. 수동 금리경로와 공식 SEP는 구분 표시.

CME 공식 데이터 상품: https://www.cmegroup.com/market-data/market-data-api/fedwatch-api.html

개인 투자 참고용. 시장 데이터의 실시간 호가 서비스가 아닙니다.
