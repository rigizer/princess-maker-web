# 캐릭터 모델 빌드

게임에서 쓰는 여섯 캐릭터의 `<스타일>.glb`와 `<스타일>.json`을 만드는 스크립트입니다. 메시, 뼈대, 모프, 텍스처를 모두 코드로 생성합니다.

| 스타일 | 캐릭터 | 삼각형 |
|---|---|---|
| `princess` | 프린세스 | 41,477 |
| `gothic` | 자정의 편지를 쓰는 사람. 일자로 자른 머리, 작은 모자, 봉투 모양 케이프, 장미 | 43,426 |
| `elf` | 강의 수호자. 한 갈래로 땋은 은발, 긴 귀, 반 케이프, 버들잎 장식 | 47,164 |
| `sailor` | 항구의 항해사. 짧은 단발, 항해사 모자, 더블 코트, 나침반 | 48,491 |
| `idol` | 아이돌. 높이가 다른 양 갈래 머리, 흰 재킷, 꽃잎 치마, 부츠 | 46,685 |
| `shrine` | 첫눈 날의 무녀. 낮게 묶은 검은 머리, 흰 고소데와 붉은 하카마, 방울 | 42,637 |

파일마다 재질은 8개이고, 게임에서 외곽선, 앞머리 그림자, 눈썹을 더해 14번에 그립니다.

## 준비

- Python 3.13과 `requirements.txt`의 패키지(Blender는 `bpy` 모듈로 설치됩니다)
- Node.js 22와 `package.json`의 패키지
- Chromium(의상과 얼굴 텍스처를 그릴 때 사용)

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm install
```

## 빌드

```sh
export PYTHON=$PWD/.venv/bin/python
./release.sh              # 여섯 개 모두
./release.sh elf idol     # 지정한 스타일만
```

결과는 `build/<스타일>/`에 생기고 하나에 2분 정도 걸립니다. 두 파일을 함께 `public/models/`로 옮깁니다.
Chromium이 `/usr/bin/chromium`이 아니면 `CHROMIUM`에 경로를 지정합니다.
같은 환경에서는 바이트까지 같은 파일이 나옵니다. 운영체제나 패키지 버전이 다르면 조금 달라질 수 있으니 위 표의 삼각형 수로 확인합니다.

빌드 중 `hair group fringe_shadow has no bone`이라는 경고가 한 번 나오고 json의 `warnings`에도 남습니다. 앞머리를 표시해 두는 작업용 그룹이라 뼈가 없는 것이 맞고, 내보낸 파일에는 들어가지 않습니다.

## 구성

| 폴더 | 내용 |
|---|---|
| `shared/body` | 몸, 뼈대, 체형과 나이 모프, 기본 자세. `hands`에는 손과 손가락 자세가 있습니다 |
| `shared/face` | 얼굴, 눈매, 표정 |
| `shared/hair` | 머리카락을 만드는 도구와 기본 수치(`params.json`) |
| `shared/outfit` | 옷을 만드는 도구, 주름, 신발, 그림 도구 |
| `shared/assemble` | 부위를 합치고 압축해 glb와 json으로 내보냅니다 |
| `styles/<스타일>` | 그 스타일에만 있는 파일 |

`release.sh`는 `shared`를 `build/<스타일>/src`에 복사하고 그 위에 스타일의 `hair`와 `outfit`을 겹친 뒤 빌드합니다. 같은 이름의 파일은 스타일 쪽이 쓰입니다.
`shared/body/recipe.mjs`는 나이, 키, 팔 길이, 체형 값을 뼈 배율과 모프 값으로 바꾸는 계산식입니다.

스타일 폴더의 파일은 다음과 같습니다. `design.py`와 `pose.py`는 없으면 프린세스의 값을 씁니다.

- `design.py`: 기본 체형, 색, 얼굴, 명암, 귀, 게임에 표시할 자세 이름
- `pose.py`: 자세와 치마 둘레 표. 표는 손이 치마에 닿지 않게 하는 데 쓰입니다
- `hair/build_hair.py`, `hair/params.json`: 머리 모양. `params.json`에 없는 항목은 공통 값을 씁니다
- `hair/clearance.json`: 머리가 옷에 닿지 않도록 몸과 옷의 표면 위치를 재어 둔 표
- `outfit/build.py`, `outfit/paint.py`: 옷의 메시와 텍스처

## 고칠 때 함께 볼 것

- 옷의 뒤판이나 어깨를 바꾸면 `clearance.json`을 다시 잽니다. 스타일을 빌드하고 `$PYTHON clearance.py <스타일>`을 실행한 뒤 다시 빌드합니다. 표가 따로 있는 스타일은 `gothic`, `sailor`, `shrine`이고, 나머지는 `shared/hair/clearance.json`을 씁니다. 옷을 바꾸지 않았다면 다시 잴 필요가 없습니다. 표가 달라지면 머리 모양도 조금 달라집니다. `gothic`과 `sailor`의 표는 지금보다 앞선 의상에서 잰 값이므로, 다시 재면 머리가 조금 달라집니다. 바뀐 모습은 눈으로 확인합니다.
- `sailor`의 코트를 바꾸면 빌드 기록에 나오는 `SKIRTW` 표를 `pose.py`에 옮깁니다. 모자의 위치는 `hair/caprim.py` 하나로 정하고 모자와 머리가 함께 씁니다.
- `idol`의 `hair/params.json`은 `hair/params.py`가 쓰는 파일입니다. 수치는 `params.py`에서 바꾸고 실행합니다.
- `elf`의 땋은 머리는 자세를 잡은 옷 위에 놓입니다. 자세나 옷을 바꾸면 머리 모양도 확인합니다.
- `shrine`의 소매와 방울은 입은 자세에서 만든 뒤 기본 자세로 되돌립니다.
- 18세 미만에서는 어느 스타일이든 가슴과 엉덩이 조절이 적용되지 않습니다.
