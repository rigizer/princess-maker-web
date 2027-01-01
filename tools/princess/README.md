# 프린세스 모델 빌드

앱에서 쓰는 `princess.glb`와 `princess.json`을 만드는 스크립트입니다. 메시, 뼈대, 모프, 텍스처를 모두 코드로 생성합니다.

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
PYTHON=$PWD/.venv/bin/python ./release.sh
```

결과는 `build/`에 생기고 2분 정도 걸립니다. Chromium이 `/usr/bin/chromium`이 아니면 `CHROMIUM`에 경로를 지정합니다.
다시 빌드한 파일은 바이트까지 같지 않을 수 있으니 삼각형 수(41,485)와 메시 수(8)로 확인합니다.

## 구성

| 폴더 | 내용 |
|---|---|
| `body` | 몸, 뼈대, 체형과 나이 모프, 자세. `hands`에는 손과 손가락 자세가 있습니다 |
| `hair` | 머리카락, 리본, 티아라, 귀걸이. 수치는 `params.json`에서 바꿉니다. `clearance.json`은 머리가 옷에 닿지 않도록 몸과 옷의 뒷면 위치를 재어 둔 표입니다 |
| `outfit` | 드레스와 신발 |
| `face` | 얼굴과 표정 |
| `assemble` | 부위를 합치고 압축해 `princess.glb`로 내보냅니다 |

`body/recipe.mjs`는 나이, 키, 팔 길이, 체형 값을 뼈 배율과 모프 값으로 바꾸는 계산식입니다.
