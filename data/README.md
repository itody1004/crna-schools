# Data Layout

데이터는 루트에 직접 두지 않고 `data/` 하위로 분리한다.

- `raw/`: 원본(불변) 입력 데이터
  - `crna_schools_seed.csv`
- `processed/`: 가공/중간 산출물(필요 시)

규칙:
- 원본 파일은 가능한 파일명/경로를 고정한다.
- ETL 기본 입력은 `data/raw/crna_schools_seed.csv`를 사용한다.
- 민감정보 파일은 `data/`에 두지 않고 별도 비공개 경로를 사용한다.
