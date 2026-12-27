# 분기 자산배분 + 원/달러 3년 평균 틸팅 대시보드

정적 자산배분(**주식 55% · 채권 20% · 금 10% · 현금성 15%**)과 **원/달러 3년 이동평균 ±3% 틸팅(금 예외)**을 **매분기 초(1·4·7·10월 첫 영업일)**에 기계적으로 운용하기 위한 자동화 대시보드입니다.

## 5분 GitHub Pages + 자동화 배포 방법

1. GitHub에서 새 저장소(Repository)를 생성합니다. (예: `my-asset-dashboard`, Public 권장)
2. 이 압축 파일의 모든 파일(`index.html`, `data/`, `scripts/`, `.github/`, `requirements.txt`)을 저장소에 업로드합니다.
3. 저장소 상단 **`Settings → Pages`**로 이동해 `Source: Deploy from a branch`, `Branch: main / (root)`를 선택하고 **Save**를 누릅니다.
4. 저장소 상단 **`Actions`** 탭으로 이동해 **`Update USD/KRW 3Y MA Data`** 워크플로우를 클릭하고 **`Run workflow`**를 한 번 눌러 최신 원/달러 3년 데이터를 즉시 갱신합니다.
5. 발급된 `https://<본인아이디>.github.io/<저장소이름>/` 주소를 PC·스마트폰 홈 화면에 추가해 사용하시면, 이후 매 영업일 오전 7시(KST)마다 환율과 목표 비중이 자동 업데이트됩니다.
