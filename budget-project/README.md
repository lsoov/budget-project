# Python 파일 기반 콘솔 가계부

## 1. 프로젝트 소개

본 프로젝트는 Python을 활용하여 개발한 파일 입출력 기반 콘솔 가계부 프로그램입니다.

수입과 지출 내역을 추가하고 조회하는 기본 기능부터 거래 수정 및 삭제, 조건별 검색, 월별 요약, 예산 설정, 카테고리 관리, CSV 가져오기 및 내보내기까지 다양한 기능을 제공합니다.

프로그램 종료 후에도 데이터가 유지될 수 있도록 JSONL 파일을 활용하였으며, 제너레이터, 데코레이터, 타입 힌트 및 모듈 분리를 적용하여 유지보수가 가능한 구조로 설계하였습니다.

## 2. 개발 환경

| 항목 | 내용 |
|---|---|
| 프로그래밍 언어 | Python 3.10 이상 |
| 개발 도구 | Visual Studio Code |
| 실행 환경 | Windows PowerShell |
| 데이터 저장 방식 | JSONL |
| CSV 입출력 | Python csv 모듈 |
| 외부 라이브러리 | 사용하지 않음 |

Python 표준 라이브러리만 사용하였으므로 별도의 pip install이 필요하지 않습니다.

## 3. 프로젝트 폴더 구조

```text
budget-project/
│
├── budget_app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── models.py
│   ├── repository.py
│   ├── service.py
│   └── decorators.py
│
├── data/
│   ├── transactions.jsonl
│   ├── categories.jsonl
│   ├── budgets.jsonl
│   └── app.log
│
├── README.md
└── export.csv
```

※ app.log와 export.csv는 프로그램 실행 과정에서 생성됩니다.

### 파일별 역할

| 파일명 | 역할 |
|---|---|
| __main__.py | 프로그램 실행 시작점 |
| cli.py | 사용자 명령어와 입력 처리 |
| models.py | 거래 데이터 구조 및 입력값 검증 |
| repository.py | JSONL 파일 저장 및 불러오기 |
| service.py | 거래, 검색, 요약, 예산 등 핵심 기능 |
| decorators.py | 실행 로그 및 실행 시간 측정 |
| README.md | 프로그램 설명 및 사용 방법 |

### 데이터 저장 파일

| 파일명 | 저장 데이터 |
|---|---|
| transactions.jsonl | 수입 및 지출 내역 |
| categories.jsonl | 등록된 카테고리 |
| budgets.jsonl | 월별 예산 |
| app.log | 프로그램 실행 기록 |

모든 데이터 파일은 프로젝트 내부의 data 폴더에 저장됩니다.

저장 파일이 존재하지 않으면 자동으로 생성됩니다.

카테고리 파일이 비어 있으면 다음 기본 카테고리를 자동으로 등록합니다.

- food
- transport
- rent
- shopping
- salary
- allowance
- health
- etc

## 4. 프로그램 실행 방법

### 4-1. 개발 환경 준비

1. Python 3.10 이상을 설치합니다.
2. Visual Studio Code를 실행합니다.
3. budget-project 폴더를 엽니다.
4. 상단 메뉴에서 Terminal → New Terminal을 선택합니다.
5. 터미널의 현재 경로가 budget-project인지 확인합니다.

### 4-2. 문법 검사

아래 명령어를 입력하면 Python 파일의 문법을 검사할 수 있습니다.

```powershell
py -m compileall -q budget_app
```

### 4-3. 프로그램 실행

```powershell
py -m budget_app
```

### 4-4. 도움말 확인

```powershell
py -m budget_app -help
```

프로그램에서 사용할 수 있는 전체 명령어를 확인할 수 있습니다.

### 4-5. 데이터 저장 위치 변경

기본 저장 위치는 data 폴더입니다.

다음과 같이 -data-dir 옵션을 사용하면 저장 폴더를 변경할 수 있습니다.

```powershell
py -m budget_app -data-dir demo_data list
```

주의: -data-dir 옵션은 명령어 앞에 입력합니다.

## 5. 주요 기능 및 실행 명령어

### ① 거래 추가 (add)

날짜, 타입, 카테고리, 금액, 메모, 태그를 대화형으로 입력합니다.

실행 명령어:

```powershell
py -m budget_app add
```

입력 예시:

```text
날짜(YYYY-MM-DD): 2026-12-26
타입(income/expense): expense
카테고리: food
금액(양수): 15000
메모(선택): 점심
태그(쉼표로 구분): meal
```

저장 결과:

```text
[저장 완료] id=TX-000001
```

거래 ID는 자동으로 생성됩니다.

### ② 거래 목록 조회 (list)

최신순으로 거래 내역을 조회합니다.

```powershell
py -m budget_app list -limit 10
```

-limit 옵션으로 조회할 거래 개수를 설정할 수 있습니다.

### ③ 거래 검색 (search)

날짜, 카테고리, 타입, 메모, 태그를 기준으로 거래를 검색합니다.

메모 검색:

```powershell
py -m budget_app search -q 점심
```

카테고리 검색:

```powershell
py -m budget_app search -category food
```

타입 검색:

```powershell
py -m budget_app search -type expense
```

태그 검색:

```powershell
py -m budget_app search -tag meal
```

기간 검색:

```powershell
py -m budget_app search -from 2026-12-01 -to 2026-12-31
```

여러 조건을 함께 사용할 수도 있습니다.

```powershell
py -m budget_app search -from 2026-12-01 -to 2026-12-31 -type expense -category food
```

### ④ 월별 요약 (summary)

월별 수입, 지출, 잔액과 카테고리별 지출 TOP을 확인합니다.

```powershell
py -m budget_app summary -month 2026-12 -top 3
```

출력 항목:

- 총수입
- 총지출
- 잔액
- 카테고리별 지출 TOP N
- 예산 및 사용률
- 예산 초과 경고

### ⑤ 예산 설정 및 조회 (budget)

월별 예산을 설정합니다.

```powershell
py -m budget_app budget set -month 2026-12 -amount 500000
```

예산 조회:

```powershell
py -m budget_app budget show -month 2026-12
```

월별 요약을 실행하면 예산 사용률과 초과 여부를 함께 확인할 수 있습니다.

### ⑥ 카테고리 관리 (category)

카테고리 목록 조회:

```powershell
py -m budget_app category list
```

카테고리 추가:

```powershell
py -m budget_app category add
```

카테고리 삭제:

```powershell
py -m budget_app category remove -name test_temp
```

이미 거래에서 사용 중인 카테고리는 삭제할 수 없도록 처리하였습니다.

### ⑦ 거래 수정 (update)

본 프로그램은 옵션 기반 수정 방식을 사용합니다.

메모 수정:

```powershell
py -m budget_app update -id TX-000001 -memo "점심 식사 수정"
```

금액 수정:

```powershell
py -m budget_app update -id TX-000001 -amount 20000
```

카테고리 수정:

```powershell
py -m budget_app update -id TX-000001 -category shopping
```

여러 필드를 동시에 수정할 수 있습니다.

### ⑧ 거래 삭제 (delete)

거래 ID를 이용하여 특정 내역을 삭제합니다.

```powershell
py -m budget_app delete -id TX-000001
```

존재하지 않는 ID를 입력하면 삭제 실패 메시지를 출력합니다.

### ⑨ CSV 가져오기 (import)

CSV 파일의 거래 내역을 일괄 등록합니다.

```powershell
py -m budget_app import -from export.csv
```

처리 결과:

```text
[완료] imported=1, skipped=0
```

CSV 파일의 유효한 거래는 새로운 거래 ID를 부여하여 저장합니다.

동일한 CSV를 여러 번 가져오면 거래가 중복 등록될 수 있습니다.

### ⑩ CSV 내보내기 (export)

월별 거래 내역을 CSV 파일로 저장합니다.

```powershell
py -m budget_app export -out export.csv -month 2026-12
```

기간별 내보내기:

```powershell
py -m budget_app export -out export.csv -from 2026-12-01 -to 2026-12-31
```

월 조건 또는 시작일과 종료일 조건 중 하나를 반드시 입력해야 합니다.

## 6. 평가자 실습 가이드

평가자가 프로그램을 직접 실행하고 기능을 확인할 수 있도록 별도의 demo_data 폴더를 사용하는 실습 절차입니다.

기존 data 폴더의 거래 내역을 변경하지 않고 테스트할 수 있습니다.

모든 명령어는 VS Code의 PowerShell 터미널에서 실행합니다.

### 실습 1. 프로그램 도움말 확인

```powershell
py -m budget_app -help
```

확인할 내용:

- 프로그램이 정상 실행되는지 확인
- 사용 가능한 명령어가 출력되는지 확인

### 실습 2. 카테고리 목록 확인

```powershell
py -m budget_app -data-dir demo_data category list
```

확인할 내용:

- 데이터 폴더가 자동 생성되는지 확인
- 기본 카테고리가 자동으로 등록되는지 확인

### 실습 3. 거래 추가

```powershell
py -m budget_app -data-dir demo_data add
```

다음 정보를 입력합니다.

```text
날짜: 2026-12-26
타입: expense
카테고리: food
금액: 15000
메모: 점심
태그: meal
```

확인할 내용:

- 대화형 입력 기능
- 날짜와 금액 검증
- 카테고리 검증
- 거래 ID 자동 생성
- JSONL 파일에 데이터 저장

### 실습 4. 거래 목록 조회

```powershell
py -m budget_app -data-dir demo_data list -limit 10
```

확인할 내용:

- 거래 내역 조회
- 최신순 정렬
- 조회 개수 제한

### 실습 5. 거래 검색

```powershell
py -m budget_app -data-dir demo_data search -tag meal
```

확인할 내용:

- 태그 조건에 맞는 거래 검색

### 실습 6. 거래 수정

```powershell
py -m budget_app -data-dir demo_data update -id TX-000001 -memo "점심 식사 수정"
```

확인할 내용:

- 옵션 기반 거래 수정
- 기존 거래 ID 유지
- 수정 내용 저장

### 실습 7. 예산 설정 및 월별 요약

먼저 예산을 10,000원으로 설정합니다.

```powershell
py -m budget_app -data-dir demo_data budget set -month 2026-12 -amount 10000
```

월별 요약을 실행합니다.

```powershell
py -m budget_app -data-dir demo_data summary -month 2026-12 -top 3
```

확인할 내용:

- 총수입 및 총지출 계산
- 잔액 계산
- 카테고리별 지출 TOP 출력
- 예산 사용률 계산
- 예산 초과 경고 출력

15,000원 지출과 10,000원 예산을 사용한 경우 예산 사용률은 150%입니다.

### 실습 8. CSV 내보내기 및 가져오기

CSV 내보내기:

```powershell
py -m budget_app -data-dir demo_data export -out demo_export.csv -month 2026-12
```

CSV 가져오기:

```powershell
py -m budget_app -data-dir demo_data import -from demo_export.csv
```

확인할 내용:

- CSV 파일 생성
- CSV 헤더 확인
- 거래 데이터 가져오기
- 가져오기 및 건너뛰기 건수 확인

### 실습 9. 거래 삭제

```powershell
py -m budget_app -data-dir demo_data delete -id TX-000001
```

목록 조회를 통해 해당 거래가 삭제되었는지 확인합니다.

### 실습 10. 사용 중인 카테고리 삭제 방지

```powershell
py -m budget_app -data-dir demo_data category remove -name food
```

거래에 사용 중인 카테고리는 삭제되지 않아야 합니다.

예상 결과:

```text
[오류] 사용 중인 카테고리는 삭제할 수 없습니다.
```

## 7. CSV 파일 스키마

CSV 파일은 UTF-8 인코딩과 헤더를 포함합니다.

| 컬럼명 | 필수 여부 | 설명 |
|---|---|---|
| date | 필수 | 거래 날짜 (YYYY-MM-DD) |
| type | 필수 | income 또는 expense |
| category | 필수 | 등록된 카테고리 |
| amount | 필수 | 양의 정수 |
| memo | 선택 | 거래 메모 |
| tags | 선택 | 쉼표로 구분된 태그 |

CSV 예시:

```csv
date,type,category,amount,memo,tags
2026-12-26,expense,food,15000,점심 식사,meal
2026-12-26,income,salary,300000,급여,pay
```

## 8. 핵심 기술 설명

### 8-1. 데이터 모델 및 타입 힌트

파일: models.py

dataclass를 사용하여 Transaction 데이터 클래스를 정의하였습니다.

거래 ID, 타입, 날짜, 금액, 카테고리, 메모, 태그를 관리합니다.

타입 힌트를 사용하여 함수의 매개변수와 반환값의 자료형을 명확하게 표현하였습니다.

또한 __post_init__()을 통해 날짜, 금액, 거래 유형 등의 입력값을 검증합니다.

### 8-2. 제너레이터 (Generator)

파일: repository.py

JsonlFile 클래스의 read_records() 메서드에서 yield를 사용하였습니다.

JSONL 파일을 한 번에 모두 읽는 대신 한 줄씩 데이터를 반환합니다.

이를 통해 대량의 거래 내역을 순차적으로 처리할 수 있습니다.

거래 목록 조회에서 limit이 지정된 경우 heapq.nlargest()를 사용하여 필요한 개수의 최신 거래를 선택합니다.

검색과 통계 기능은 제너레이터로 원본 데이터를 읽은 뒤 조건에 맞는 결과를 처리합니다.

### 8-3. 데코레이터 (Decorator)

파일: decorators.py

log_execution 데코레이터를 구현하였습니다.

functools.wraps를 이용해 원본 함수의 메타데이터를 보존하고, time.perf_counter()로 함수 실행 시간을 측정합니다.

실행 시작, 성공, 실패 및 실행 시간을 로그 파일에 기록합니다.

service.py의 거래 추가, 수정, 삭제, 검색, 예산 설정 등 주요 기능에 적용하였습니다.

### 8-4. 모듈 분리

프로그램의 책임에 따라 파일을 분리하였습니다.

- CLI: 사용자 명령어 처리
- Service: 가계부 업무 로직
- Repository: 파일 입출력 및 데이터 관리
- Model: 데이터 구조 및 검증

이를 통해 각 파일의 역할을 구분하고 유지보수성을 높였습니다.

### 8-5. 데이터 안전성

거래 수정 및 삭제 시 임시 파일을 생성한 다음 원본 파일과 교체합니다.

또한 사용 중인 카테고리 삭제를 방지하고 입력값 오류, 존재하지 않는 거래 ID 등의 예외 상황을 처리합니다.

## 9. 데이터 저장 확인

프로그램에 입력한 데이터가 실제 파일에 저장되었는지 PowerShell에서 확인할 수 있습니다.

거래 데이터:

```powershell
Get-Content -Encoding UTF8 .\data\transactions.jsonl
```

카테고리 데이터:

```powershell
Get-Content -Encoding UTF8 .\data\categories.jsonl
```

예산 데이터:

```powershell
Get-Content -Encoding UTF8 .\data\budgets.jsonl
```

프로그램을 종료하고 다시 실행해도 기존 데이터는 유지됩니다.

## 10. 오류 처리 및 종료 코드

오류가 발생하면 스택 트레이스 대신 오류 원인과 해결 힌트를 출력합니다.

예를 들어 등록되지 않은 카테고리를 입력하거나 사용 중인 카테고리를 삭제하려는 경우 오류 메시지를 출력합니다.

종료 코드:

| 종료 코드 | 의미 |
|---|---|
| 0 | 정상 종료 |
| 1 | 일반 오류 |
| 130 | 사용자 중단 |

PowerShell에서 직전 명령의 종료 코드를 확인하는 방법:

```powershell
$LASTEXITCODE
```

## 11. 프로젝트 최종 확인 항목

- 거래 추가
- 거래 목록 조회
- 거래 검색
- 월별 요약
- 예산 설정 및 조회
- 카테고리 추가, 조회, 삭제
- 거래 수정
- 거래 삭제
- CSV 가져오기 및 내보내기
- JSONL 영구 저장
- 제너레이터 적용
- 데코레이터 적용
- 타입 힌트 적용
- 모듈 분리
- 예외 처리 및 종료 코드

## 12. 마무리

본 프로젝트는 Python 표준 라이브러리를 활용하여 개발한 파일 기반 콘솔 가계부입니다.

기본적인 거래 관리 기능뿐 아니라 데이터의 영구 저장, 검색, 통계, 예산 관리 및 CSV 입출력을 구현하였습니다.

또한 제너레이터, 데코레이터, 타입 힌트 및 모듈 분리를 통해 유지보수 가능한 프로그램 구조를 설계하는 것을 목표로 하였습니다.