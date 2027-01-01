# Luna Atelier · Princess Maker Web

일본 애니메이션풍의 3D 캐릭터를 꾸미는 브라우저 게임입니다. 여섯 가지 스타일 중 하나를 골라 머리색과 의상 색을 맞추고 표정을 바꿔 보세요. 캐릭터를 한 바퀴 돌리면 옆모습과 뒷모습까지 확인할 수 있습니다. 마음에 드는 조합을 저장하면 다음에 같은 브라우저에서 이어서 꾸밀 수 있습니다.

PC, 태블릿, 모바일에서 한국어·영어·일본어로 플레이할 수 있습니다. WebGL 2를 지원하는 브라우저가 필요합니다.

앞으로의 개선 계획은 [개발 로드맵](ROADMAP.md)에서 확인할 수 있습니다.

## 여섯 가지 스타일

[![게임에서 정면으로 본 여섯 가지 기본 스타일. 윗줄은 고딕 로맨틱, 판타지 엘프, 세일러 순이며 아랫줄은 아이돌, 프린세스, 무녀 순입니다.](docs/images/styles.png)](docs/images/styles.png)

| 스타일 | 기본 외형 |
| --- | --- |
| 고딕 로맨틱 | 검은 장갑과 코르셋을 진홍색 드레스에 맞추고 머리 양옆에 붉은 꽃을 달았습니다. |
| 판타지 엘프 | 은발 사이로 뾰족한 귀가 보이고 청록색 드레스의 어깨에 금빛 잎 장식이 있습니다. |
| 세일러 | 파란 단발과 흰 블라우스에 남색 칼라와 붉은 리본을 더했습니다. |
| 아이돌 | 분홍색 양 갈래 머리와 보석 장식, 윙크가 특징입니다. |
| 프린세스 | 끝이 분홍빛으로 물드는 긴 금발에 별 티아라를 쓰고, 달과 별을 수놓은 연보라색 드레스 아래로 크림색과 분홍색 치마를 겹쳐 입었습니다. |
| 무녀 | 긴 흑발에 구슬이 달린 꽃 장식을 꽂고 넓은 흰 소매와 붉은 치마를 입었습니다. |

확대하면 눈동자에 비치는 빛과 속눈썹, 머리카락 결을 살펴볼 수 있습니다. 전신을 보면 스타일마다 다른 자세와 치마의 주름이 드러납니다. 프린세스를 좌우로 돌리면 등을 따라 내려오는 긴 머리와 치맛단의 금빛 자수, 머리와 허리의 리본까지 확인할 수 있습니다.

[![프린세스의 전신을 0도와 30도, 90도, 180도에서 본 모습](docs/images/rotation.png)](docs/images/rotation.png)

## 게임 화면

| PC · 1366 × 800 | 모바일 · 390 × 844 |
| :---: | :---: |
| [![왼쪽에 편집 탭, 중앙에 캐릭터, 오른쪽에 체형 조절 패널이 보이는 PC 화면](docs/images/desktop.png)](docs/images/desktop.png) | [![캐릭터 아래에 편집 탭과 두 열의 슬라이더가 배치된 모바일 화면](docs/images/mobile.png)](docs/images/mobile.png) |

[![프린세스의 13세, 18세, 30세 전신과 18세의 뒷모습](docs/images/princess.png)](docs/images/princess.png)

캐릭터 모델과 의상, 텍스처는 이 프로젝트에서 직접 제작했습니다.

이미지를 누르면 원본 크기로 볼 수 있습니다. 세로 화면에서는 조절 패널 안을 위아래로 스크롤해 나머지 항목을 확인하세요.

## 플레이 방법

1. 편집 패널의 **캐릭터 스타일**에서 초상화를 누릅니다. 머리와 의상뿐 아니라 체형과 표정도 해당 스타일의 기본값으로 바뀝니다. **랜덤**을 누르면 스타일과 세부 설정이 함께 바뀝니다.
2. 탭을 선택하고 슬라이더나 색상표로 원하는 부분을 바꿉니다. 결과는 캐릭터에 즉시 반영됩니다. 프린세스는 얼굴·헤어·표정 탭에서 상반신을, 체형·의상 탭에서 전신을 비춥니다. 자세를 고르면 손이 보이는 구도로 옮겨 갑니다.
3. 캐릭터를 좌우로 드래그하거나 스와이프합니다. 하단의 좌우 화살표는 30°씩 회전하고, 각도 표시를 누르면 자동 회전이 시작되거나 멈춥니다. **−**로 전신을 보고 **+**로 얼굴을 확대할 수 있습니다.
4. 오른쪽 위의 **저장**을 누릅니다. 저장 공간은 한 칸이며 새로 저장하면 이전 캐릭터를 덮어씁니다.

| 편집 탭 | 바꿀 수 있는 항목 |
| --- | --- |
| 체형 | 나이(프린세스 13~30세, 나머지 스타일 20~60세), 키(150~190cm), 체격, 가슴, 허리, 엉덩이, 팔 길이, 피부색 |
| 얼굴 | 턱 너비로 조절하는 얼굴형, 눈동자색, 피부색, 프린세스의 눈매(둥근·처진·올라간)와 눈빛(맑음·반짝임·이슬) |
| 헤어 | 머리색, 머리 길이, 프린세스의 머리끝 색 |
| 의상 | 의상 색상 |
| 표정 | 기본, 윙크, 미소, 프린세스의 자세(손 모으기·가슴에 손·팔 벌리기) |

프린세스는 나이에 따라 얼굴과 체형, 등신이 함께 달라집니다. 나머지 스타일에서는 나이가 눈의 세로 비율에 반영됩니다. 프린세스의 키를 직접 정하지 않았다면 나이에 맞는 키로 바뀝니다. 18세 미만에서는 가슴과 엉덩이 조절이 숨고 중립으로 고정됩니다. 저장한 값은 18세부터 다시 적용됩니다. 신체 수치는 캐릭터의 비율을 바꾸기 위한 값이므로 실제 신체 치수와 차이가 있습니다.

**실행 취소·다시 실행**으로 최근 편집 상태를 오갈 수 있습니다. **초기화**를 누르면 현재 스타일의 기본 외형과 처음 시점으로 돌아갑니다. 저장하기 전에는 기존 저장본이 유지됩니다.

## 서비스 구조

GitHub Pages가 게임 파일을 제공하고, 브라우저에서 캐릭터 생성과 편집을 처리합니다. 프린세스는 `public/models`의 모델 파일을 불러와 설정값에 맞게 변형하고, 나머지 스타일은 코드로 생성합니다. 모델 파일을 읽지 못하면 프린세스도 코드로 만든 모델을 표시합니다. 별도 API 서버는 필요하지 않습니다.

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
| [src/Stage.jsx](src/Stage.jsx) | 캔버스, 포인터 회전, 불러오기 표시 |
| [src/viewer.js](src/viewer.js) | 카메라, 조명, 렌더 루프, 모델 교체와 WebGL 자원 관리 |
| [src/turntable.js](src/turntable.js) | 회전 각도와 자동 회전 |
| [src/quality.js](src/quality.js) | 실측 프레임 시간에 따른 해상도와 외곽선 조절 |
| [src/meter.js](src/meter.js) | `?fps=1`로 켜는 성능 표시 |
| [src/merge.js](src/merge.js) | 색과 재질이 다른 부품을 한 메시로 병합 |
| [src/princess](src/princess) | 프린세스 모델 파일의 불러오기, 체형 변형, 명암, 머리카락과 치마의 흔들림 |
| [public/models](public/models) | 게임에서 불러오는 프린세스 모델 |
| [tools/princess](tools/princess) | 프린세스 모델을 만드는 스크립트 |
| [src/StyleGallery.jsx](src/StyleGallery.jsx) | 스타일 선택 버튼과 초상화 |
| [src/model.js](src/model.js) | 캐릭터의 3D 메시 생성 및 조립 |
| [src/arms.js](src/arms.js) | 체형과 팔 길이에 맞춘 팔과 손의 위치 및 윤곽 |
| [src/atelier.js](src/atelier.js) | 옷감과 장신구의 공통 형상 |
| [src/hairstyle.js](src/hairstyle.js) | 스타일별 머리 모양과 장식 |
| [src/hairMesh.js](src/hairMesh.js) | 굽은 머리카락의 굵기와 윤곽, 빛이 반사되는 부분 표현 |
| [src/costume.js](src/costume.js) | 스타일별 의상과 장식 |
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

시스템에 `/usr/bin/chromium`이 있으면 해당 브라우저를 사용합니다. [테스트 스크립트](check.mjs)는 네 가지 화면 크기에서 캔버스와 WebGL, 초상화 버튼의 위치를 확인하고 스타일별 기본값과 언어 변경, 편집 이력, 저장 복원, 랜덤, 초기화, 한 바퀴 회전을 검사합니다.

모델 파일을 불러오는 기능은 [시험용 마네킹](scripts/stand-in.mjs)으로 검사합니다. 체형 슬라이더의 양 끝, 손과 얼굴의 위치, 윙크, 움직임 줄이기 설정, 드로우콜 수를 확인합니다. 저장소의 프린세스 모델로는 나이별 비율과 눈매, 자세, 뒷머리의 위치를 검사합니다.

### 성능 확인

게임 주소 뒤에 `?fps=1`을 붙이면 현재 fps와 추정한 화면 주사율, 최근 10초의 최저 fps, 평균 fps, CPU 시간, 드로우콜이 표시됩니다. 자동 회전을 시작하면 평균을 처음부터 다시 잽니다. 해상도 자동 조절을 끄고 비교하려면 `&quality=0`을 함께 붙입니다.

프레임은 화면 주사율에 맞춰 그리고, 60fps를 지키지 못할 때만 해상도를 낮춥니다. 절전 모드나 브라우저 정책 때문에 120Hz 화면에서도 60Hz 이하로 제한되는 휴대폰이 있습니다.

```sh
npm run bench
```

390×844 화면에서 CPU를 4배와 6배로 늦춰 여섯 스타일의 프레임당 CPU 시간, 드로우콜, 삼각형, 메모리 할당량을 잽니다. GPU가 그리는 시간은 빠져 있으므로 이 수치로 휴대폰의 fps를 판단할 수 없습니다. 실제 fps는 휴대폰에서 `?fps=1`로 확인하세요. `edit frame ms`는 슬라이더를 한 번 움직였을 때 입력을 처리하고 그 결과를 그리는 프레임의 시간이고, `JS ms/edit`은 입력 사이에 이어지는 평소 프레임까지 더한 시간입니다. `-- --stand-in`을 붙이면 프린세스를 시험용 마네킹으로 잽니다. 저장소 밖의 모델은 `-- --model 폴더`로 잽니다.

### 프린세스 모델 파일

`public/models/princess.json`과 `princess.glb`를 함께 둡니다. 정면(+Z)을 보는 모델이어야 하고 발이 원점에 있어야 합니다. 뼈 이름은 VRM 휴머노이드 이름을 따릅니다. 재질 이름은 `skin`, `skin_face`, `face`, `iris`, `hair`, `gown_main`, `gown_trim`, `metal`입니다. 모프 이름은 [rig.js](src/princess/rig.js)에서 확인할 수 있습니다. meshopt와 WebP로 압축한 GLB도 읽습니다.

색을 바꿀 수 있는 재질(`skin`, `skin_face`, `iris`, `hair`, `gown_main`)의 텍스처는 무채색에 가깝게 그리고, 재질 색은 설정한 색으로 바뀝니다. 정점색은 색이 아니라 세기입니다. R은 외곽선 굵기, G는 가려진 정도(1이면 열린 곳), B는 윤기이며 `face`에서 B가 0이면 눈썹처럼 머리색을 입습니다. A가 0이면 `hair`에서는 얼굴에 그림자를 드리우는 앞머리, 옷에서는 스타킹, `face`에서는 눈의 반사광입니다. `hair` 텍스처의 알파는 머리끝 색이 들어갈 자리(0이면 머리끝 색)이고, 재질의 사용자 속성 `soft_tip`이 있을 때 쓰입니다. 외곽선과 앞머리 그림자를 포함한 드로우콜은 14번을 넘지 않아야 합니다.

눈매와 눈빛은 `eye_droopy`, `eye_upturned`, `hl_sparkle`, `hl_dew` 모프로 바꿉니다.

`princess.json`은 `{}`만 있어도 됩니다. 필요한 항목만 적어 기본값을 바꿉니다.

| 키 | 기본값과 역할 |
| --- | --- |
| `model` | `princess.glb`. 파일을 교체할 때 이름을 바꾸면 이전 캐시를 피할 수 있습니다. |
| `height` | `1.72`. 왕관을 뺀 모델의 높이입니다. 키 172cm일 때의 모습으로 만듭니다. |
| `figure` | 나이와 키의 비율입니다. `crown`은 왕관을 뺀 높이, `figurePerCm`은 키 1cm에 해당하는 길이, `armGain`은 팔 길이의 반영 비율, `headHeightExponent`는 키에 따라 머리가 커지는 정도입니다. `table`에는 나이별 등신(`heads`)과 추천 키(`defaultHeight`), 팔, 어깨, 몸통, 목의 배율(`arm`, `shoulder`, `spine`, `neck`)을 적습니다. 계산식은 [recipe.mjs](tools/princess/body/recipe.mjs)에 있고 게임과 제작 도구가 함께 씁니다. 몸통과 목의 배율에는 관절 높이 `spineY`, `neckY`, `headJointY`가 필요합니다. 다른 모델로 바꾸면서 나이를 지원하려면 `age_young`(13세에서 1)과 `age_mature`(30세에서 1) 모프가 있어야 합니다. 기준 형상은 18세입니다. `age_young__blink_L`처럼 두 모프 이름을 `__`로 이은 모프에는 두 값의 곱이 들어갑니다. |
| `bones` | `{ "head": "실제 뼈 이름" }` 형식으로 이름이 다른 뼈를 연결합니다. |
| `pose` | `{ "leftUpperArm": [x, y, z] }` 형식의 기본 자세입니다. 모델 축을 기준으로 한 각도나 쿼터니언입니다. `poses`에 `idle`, `chest`, `open` 자세를 적으면 게임에서 고를 수 있고, 이때는 뼈의 부모 좌표 쿼터니언을 씁니다. 자세가 있으면 체형과 팔 길이가 달라져도 손이 옷과 같은 간격을 지킵니다. 없으면 벌린 팔을 몸 옆으로 내립니다. |
| `tints` | 재질과 색상 설정의 연결입니다. 예를 들어 `{ "gown_trim": "dress" }`로 적습니다. |
| `materials` | `{ "hair": { "gloss": 0.4 } }` 형식으로 재질의 명암과 외곽선 값을 바꿉니다. 항목은 [soft.js](src/princess/soft.js)의 `kinds`와 같습니다. 재질의 사용자 속성에 `soft_gloss`처럼 적어도 됩니다. |
| `springs` | `[{ "group": "hair", "bones": ["hair_0", "hair_1"], "frequency": 1.5, "damping": 0.32, "limit": 14, "inward": 3 }]`. 없으면 `hair_*`, `skirt_*`, `sleeve_*` 뼈에서 찾습니다. `hair_back*`은 등을 따라 눕고, `hair_side*`, `hair_fringe*`, `hair_ribbon*`은 부위에 맞게 흔들립니다. `outfit.springs.chains`에 소매 사슬과 마디별 한도(`maxAngleDeg`)를 더할 수 있습니다. |
| `expressions` | `{ "wink": { "blink_L": 1, "smile": 0.7 }, "closes": ["joy"] }` 형식의 표정입니다. `closes`에는 눈까지 감기는 모프를 적습니다. |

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

프로젝트에는 [MIT 라이선스](LICENSE)가 적용됩니다. 배포본에 포함되는 외부 패키지의 저작권과 라이선스 전문은 [THIRD_PARTY_NOTICES.txt](public/THIRD_PARTY_NOTICES.txt)에 있으며, 패키지를 바꾸면 `npm run notices`로 갱신합니다. Great Vibes 글꼴은 [SIL Open Font License](public/Great-Vibes-LICENSE.txt)를 따릅니다.
