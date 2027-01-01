# Luna Atelier · Princess Maker Web

일본 애니메이션풍의 3D 캐릭터를 꾸미는 브라우저 게임입니다. 여섯 가지 스타일 중 하나를 골라 머리색과 의상 색을 맞추고 표정을 바꿔 보세요. 캐릭터를 한 바퀴 돌리면 옆모습과 뒷모습까지 확인할 수 있습니다. 마음에 드는 조합을 저장하면 다음에 같은 브라우저에서 이어서 꾸밀 수 있습니다.

PC, 태블릿, 모바일에서 한국어·영어·일본어로 플레이할 수 있습니다. WebGL 2를 지원하는 브라우저가 필요합니다.

앞으로의 개선 계획은 [개발 로드맵](ROADMAP.md)에서 확인할 수 있습니다.

## 여섯 가지 스타일

[![게임에서 정면으로 본 여섯 가지 기본 스타일. 윗줄은 고딕 로맨틱, 판타지 엘프, 세일러 순이며 아랫줄은 아이돌, 프린세스, 무녀 순입니다.](docs/images/styles.png)](docs/images/styles.png)

| 스타일 | 기본 외형 |
| --- | --- |
| 고딕 로맨틱 | 검정에 가까운 자주색 드레스에 와인색 안감과 레이스를 더했습니다. 머리 한쪽에는 꽃 장식을 달고 반대쪽은 귀 뒤로 넘겨 귀걸이를 드러냈습니다. |
| 판타지 엘프 | 은발 사이로 뾰족한 귀가 보이고 청록색 드레스의 어깨에 금빛 잎 장식이 있습니다. |
| 세일러 | 파란 단발과 흰 블라우스에 남색 칼라와 붉은 리본을 더했습니다. |
| 아이돌 | 분홍색 양 갈래 머리와 보석 장식, 윙크가 특징입니다. |
| 프린세스 | 웨이브가 있는 금발에 왕관을 쓰고 보라색 드레스 위에 진주 목걸이를 걸었습니다. |
| 무녀 | 긴 흑발에 구슬이 달린 꽃 장식을 꽂고 넓은 흰 소매와 붉은 치마를 입었습니다. |

확대하면 눈동자에 비치는 빛과 속눈썹, 머리카락 결을 살펴볼 수 있습니다. 전신이 보이도록 축소하면 한 손을 허리에 얹은 자세와 긴 치마의 주름이 드러납니다. 좌우로 돌리면 옆에서 본 얼굴 윤곽과 소매의 레이스, 허리에 걸친 구슬 장식까지 확인할 수 있습니다.

[![고딕 로맨틱 스타일의 전신을 정면과 30도, 90도, 180도에서 본 모습](docs/images/rotation.png)](docs/images/rotation.png)

## 게임 화면

| PC · 1366 × 800 | 모바일 · 390 × 844 |
| :---: | :---: |
| [![왼쪽에 편집 탭, 중앙에 캐릭터, 오른쪽에 체형 조절 패널이 보이는 PC 화면](docs/images/desktop.png)](docs/images/desktop.png) | [![캐릭터 아래에 편집 탭과 두 열의 슬라이더가 배치된 모바일 화면](docs/images/mobile.png)](docs/images/mobile.png) |

이미지를 누르면 원본 크기로 볼 수 있습니다. 세로 화면에서는 조절 패널 안을 위아래로 스크롤해 나머지 항목을 확인하세요.

## 플레이 방법

1. 편집 패널의 **캐릭터 스타일**에서 초상화를 누릅니다. 머리와 의상뿐 아니라 체형과 표정도 해당 스타일의 기본값으로 바뀝니다. **랜덤**을 누르면 스타일과 세부 설정이 함께 바뀝니다.
2. 탭을 선택하고 슬라이더나 색상표로 원하는 부분을 바꿉니다. 결과는 캐릭터에 즉시 반영됩니다.
3. 캐릭터를 좌우로 드래그하거나 스와이프합니다. 하단의 좌우 화살표는 30°씩 회전하고, 각도 표시를 누르면 자동 회전이 시작되거나 멈춥니다. **−**로 전신을 보고 **+**로 얼굴을 확대할 수 있습니다.
4. 오른쪽 위의 **저장**을 누릅니다. 저장 공간은 한 칸이며 새로 저장하면 이전 캐릭터를 덮어씁니다.

| 편집 탭 | 바꿀 수 있는 항목 |
| --- | --- |
| 체형 | 나이(20~60세), 키(150~190cm), 체격, 가슴, 허리, 엉덩이, 팔 길이, 피부색 |
| 얼굴 | 턱 너비로 조절하는 얼굴형, 눈동자색, 피부색 |
| 헤어 | 머리색, 머리 길이 |
| 의상 | 의상 색상 |
| 표정 | 기본, 윙크, 미소 |

나이는 눈의 세로 비율에 반영됩니다. 신체 수치는 캐릭터의 비율을 바꾸기 위한 값이므로 실제 신체 치수와 차이가 있습니다.

**실행 취소·다시 실행**으로 최근 편집 상태를 오갈 수 있습니다. **초기화**를 누르면 현재 스타일의 기본 외형과 처음 시점으로 돌아갑니다. 저장하기 전에는 기존 저장본이 유지됩니다.

## 서비스 구조

GitHub Pages가 게임 파일을 제공하고, 브라우저에서 캐릭터 생성과 편집을 처리합니다. 3D 모델은 설정값에 따라 코드로 생성하므로 외부 모델 파일이나 별도 API 서버가 필요하지 않습니다.

```mermaid
flowchart TD
    Repo["GitHub 저장소 · main"] --> Build["GitHub Actions · Vite 빌드"]
    Build -->|dist| Pages["GitHub Pages"]
    Pages -->|HTML · CSS · JavaScript| UI
    subgraph Browser["사용자 브라우저"]
        Config["스타일별 기본값과 번역 JSON"] --> UI["React 편집 화면과 편집 이력"]
        UI <-->|캐릭터와 언어 설정| Store[("localStorage")]
        UI -->|외형 설정| Model["3D 모델과 얼굴 텍스처 생성"]
        Model --> Stage["Three.js 장면"]
        UI -->|회전과 확대·축소| Stage
        Stage --> Canvas["WebGL 2 캔버스"]
    end
```

**저장**을 누르면 현재 스타일과 세부 설정을 브라우저의 `localStorage`에 `princess` 키로 기록합니다. 언어는 선택 즉시 `lang` 키로 저장됩니다. 기기 간 동기화는 지원하지 않습니다. 사이트 데이터를 삭제하면 저장본이 사라집니다. 편집 이력은 최대 100개 상태까지 메모리에 보관하며 새로고침하면 초기화됩니다.

## 로컬 실행

Node.js 24와 npm을 준비한 뒤 저장소 루트에서 실행합니다.

```sh
npm ci
npm run dev
```

터미널에 표시된 주소를 엽니다. 프로덕션 빌드는 `npm run build`로 만들고 `npm run preview`로 확인합니다.

### 코드 구성

| 파일 | 역할 |
| --- | --- |
| [src/main.jsx](src/main.jsx) | 편집 패널, 저장, 편집 이력, 언어 전환 |
| [src/customization.js](src/customization.js) | 스타일별 기본값, 조절 범위, 색상표, 탭, 번역 로딩 |
| [src/Stage.jsx](src/Stage.jsx) | 카메라, 조명, 포인터 회전, WebGL 자원 관리 |
| [src/StyleGallery.jsx](src/StyleGallery.jsx) | 스타일 선택 버튼과 초상화 |
| [src/model.js](src/model.js) | 캐릭터의 3D 메시 생성 및 조립 |
| [src/arms.js](src/arms.js) | 체형과 팔 길이에 맞춘 팔과 손의 위치 및 윤곽 |
| [src/limb.js](src/limb.js) | 팔과 손가락에 쓰는 관 모양 단면 생성, 팔꿈치 위치 계산 |
| [src/atelier.js](src/atelier.js) | 옷감과 장신구의 공통 형상 및 재질별 메시 병합 |
| [src/hairstyle.js](src/hairstyle.js) | 스타일별 머리 모양과 장식 |
| [src/hairMesh.js](src/hairMesh.js) | 굽은 머리카락의 굵기와 윤곽, 빛이 반사되는 부분 표현 |
| [src/costume.js](src/costume.js) | 스타일별 의상과 장식 |
| [src/gothicDress.js](src/gothicDress.js) | 고딕 로맨틱 드레스의 몸판과 치마 주름, 레이스 |
| [src/gothicArms.js](src/gothicArms.js) | 고딕 로맨틱의 소매와 장갑, 허리에 얹은 손과 늘어뜨린 손 |
| [src/gothicHair.js](src/gothicHair.js) | 고딕 로맨틱의 머리 모양과 귀걸이, 꽃 장식 |
| [src/gothicCloth.js](src/gothicCloth.js) | 의상 색에 맞춘 고딕 로맨틱의 배색과 옷감 재질, 레이스 무늬 |
| [src/shading.js](src/shading.js) | 고딕 로맨틱의 피부 그림자와 머리카락 광택 |
| [src/face.js](src/face.js) | 얼굴과 코의 입체 윤곽 생성, 눈매와 표정 그리기 |
| [src/style.css](src/style.css) | 화면 크기와 방향에 따른 배치 |

### 번역 수정과 언어 추가

[src/locales](src/locales)의 `ko.json`, `en.json`, `ja.json`에서 키를 유지하고 값을 바꿉니다. 개발 서버에서는 파일을 저장하면 변경 사항이 반영됩니다. 배포본은 다시 빌드하고 배포해야 합니다.

프랑스어를 추가하려면 `en.json`을 같은 폴더에 `fr.json`으로 복사하고 `name`을 `Français`로 바꾼 뒤 나머지 문구를 번역합니다. Vite의 `import.meta.glob`이 파일 이름을 언어 코드로 사용해 선택 목록을 구성합니다. 빠진 키에는 영어 문구를 사용합니다.

### 브라우저 테스트

```sh
npx playwright install chromium
npm test
```

시스템에 `/usr/bin/chromium`이 있으면 해당 브라우저를 사용합니다. [테스트 스크립트](check.mjs)는 네 가지 화면 크기에서 캔버스와 WebGL, 초상화 버튼의 위치를 확인하고 스타일별 기본값과 언어 변경, 편집 이력, 저장 복원, 랜덤, 초기화, 한 바퀴 회전을 검사합니다. 고딕 로맨틱은 신체 수치를 최솟값과 최댓값으로 바꿔 모델이 정상적으로 생성되는지도 확인합니다.

## 개발과 기여

기능별로 커밋을 나누고 제목과 본문을 한국어로 작성합니다. 기술명과 코드 식별자는 원문을 사용할 수 있습니다.

Git Flow에 따라 모든 병합은 PR로 진행합니다. 기능은 `feature/*`에서 `develop`으로 통합합니다. 정기 배포는 `release/*`, 긴급 수정은 `hotfix/*`에서 `main`으로 병합한 뒤 `develop`에도 역반영합니다. 분기 기준과 커밋 예시는 [기여 가이드](CONTRIBUTING.md)를 참고하세요.

## GitHub Pages 배포

1. 저장소의 **Settings → Pages → Build and deployment**에서 **Source**를 **GitHub Actions**로 지정합니다.
2. `release/*` 또는 `hotfix/*`에서 `main`으로 PR을 엽니다. [배포 워크플로](.github/workflows/pages.yml)가 PR에서 빌드를 검사합니다.
3. PR을 병합하면 워크플로가 `main`을 빌드하고 `dist`를 GitHub Pages에 배포합니다. 수동으로 재배포하려면 **Actions → Build and deploy Pages → Run workflow**에서 `main`을 선택합니다.
4. 배포 완료 후 [게임 페이지](https://rigizer.github.io/princess-maker-web/)를 엽니다.

[Vite 설정](vite.config.js)의 상대 경로 덕분에 저장소 하위 경로에서도 리소스를 불러올 수 있습니다.

## 라이선스

프로젝트에는 [MIT 라이선스](LICENSE)가 적용됩니다. Great Vibes 글꼴은 [SIL Open Font License](public/Great-Vibes-LICENSE.txt)를 따릅니다.
