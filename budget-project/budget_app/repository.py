import json
from pathlib import Path
from datetime import datetime
from collections.abc import Iterator, Iterable
from typing import Any

from .models import Transaction


class JsonlFile:
    """JSONL 파일의 읽기와 쓰기를 담당하는 클래스."""

    def __init__(self, path: Path) -> None:
        self.path = path

        # 저장 폴더가 없으면 자동 생성
        self.path.parent.mkdir(parents=True, exist_ok=True)

        # 파일이 없으면 새 파일 생성
        self.path.touch(exist_ok=True)

    def read_records(self) -> Iterator[dict[str, Any]]:
        """파일을 한 줄씩 읽는 제너레이터."""

        with self.path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):

                if not line.strip():
                    continue

                try:
                    record = json.loads(line)

                    if not isinstance(record, dict):
                        raise ValueError("데이터는 객체 형태여야 합니다.")

                    yield record

                except (json.JSONDecodeError, ValueError) as error:
                    raise ValueError(
                        f"{self.path} 파일의 {line_number}번째 줄에 "
                        f"잘못된 데이터가 있습니다: {error}"
                    ) from error

    def append_record(self, record: dict[str, Any]) -> None:
        """새로운 데이터를 파일 끝에 추가."""

        with self.path.open("a", encoding="utf-8") as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    def replace_records(
        self,
        records: Iterable[dict[str, Any]]
    ) -> None:
        """임시 파일에 저장한 뒤 원본 파일을 교체."""

        temp_path = self.path.with_name(self.path.name + ".tmp")

        try:
            with temp_path.open("w", encoding="utf-8") as file:
                for record in records:
                    file.write(
                        json.dumps(record, ensure_ascii=False) + "\n"
                    )

            # 임시 파일을 원본 파일로 교체
            temp_path.replace(self.path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise


class TransactionRepository:
    """거래 내역을 관리하는 저장소."""

    def __init__(
        self,
        path: Path = Path("data/transactions.jsonl")
    ) -> None:
        self.store = JsonlFile(path)

    def iter_all(self) -> Iterator[Transaction]:
        """모든 거래를 하나씩 불러옵니다."""

        for record in self.store.read_records():
            try:
                yield Transaction(**record)

            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"거래 데이터가 올바르지 않습니다: {error}"
                ) from error

    def get_by_id(self, transaction_id: str) -> Transaction | None:
        """ID로 거래를 검색합니다."""

        for transaction in self.iter_all():
            if transaction.id == transaction_id:
                return transaction

        return None

    def add(self, transaction: Transaction) -> None:
        """새로운 거래를 저장합니다."""

        if self.get_by_id(transaction.id) is not None:
            raise ValueError("이미 존재하는 거래 ID입니다.")

        self.store.append_record(transaction.to_dict())

    def update(self, transaction: Transaction) -> bool:
        """기존 거래를 수정합니다."""

        found = False

        def updated_records() -> Iterator[dict[str, Any]]:
            nonlocal found

            for old in self.iter_all():
                if old.id == transaction.id:
                    found = True
                    yield transaction.to_dict()
                else:
                    yield old.to_dict()

        self.store.replace_records(updated_records())

        return found

    def delete(self, transaction_id: str) -> bool:
        """거래를 삭제합니다."""

        deleted = False

        def remaining_records() -> Iterator[dict[str, Any]]:
            nonlocal deleted

            for transaction in self.iter_all():
                if transaction.id == transaction_id:
                    deleted = True
                else:
                    yield transaction.to_dict()

        self.store.replace_records(remaining_records())

        return deleted


class CategoryRepository:
    """카테고리 목록을 관리하는 저장소."""

    def __init__(
        self,
        path: Path = Path("data/categories.jsonl")
    ) -> None:
        self.store = JsonlFile(path)

    def list_all(self) -> list[str]:
        """등록된 카테고리를 조회합니다."""

        categories = []

        for record in self.store.read_records():
            name = record.get("name")

            if not isinstance(name, str):
                raise ValueError("카테고리 데이터가 올바르지 않습니다.")

            categories.append(name)

        return categories

    def add(self, name: str) -> None:
        """카테고리를 추가합니다."""

        name = name.strip()

        if not name:
            raise ValueError("카테고리명을 입력해야 합니다.")

        if any(item.casefold() == name.casefold()
               for item in self.list_all()):
            raise ValueError("이미 등록된 카테고리입니다.")

        self.store.append_record({"name": name})

    def remove(self, name: str) -> bool:
        """카테고리를 삭제합니다."""

        deleted = False

        def remaining_records() -> Iterator[dict[str, Any]]:
            nonlocal deleted

            for record in self.store.read_records():
                if record.get("name") == name:
                    deleted = True
                else:
                    yield record

        self.store.replace_records(remaining_records())

        return deleted


class BudgetRepository:
    """월별 예산을 관리하는 저장소."""

    def __init__(
        self,
        path: Path = Path("data/budgets.jsonl")
    ) -> None:
        self.store = JsonlFile(path)

    def get_amount(self, month: str) -> int | None:
        """특정 월의 예산을 조회합니다."""

        for record in self.store.read_records():

            if record.get("month") == month:
                amount = record.get("amount")

                if (
                    isinstance(amount, bool)
                    or not isinstance(amount, int)
                    or amount <= 0
                ):
                    raise ValueError("예산 데이터가 올바르지 않습니다.")

                return amount

        return None

    def set_amount(self, month: str, amount: int) -> None:
        """월별 예산을 저장하거나 수정합니다."""

        try:
            parsed_month = datetime.strptime(month, "%Y-%m")

            if parsed_month.strftime("%Y-%m") != month:
                raise ValueError

        except ValueError:
            raise ValueError("월은 YYYY-MM 형식으로 입력해야 합니다.")

        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("예산은 양의 정수로 입력해야 합니다.")

        def updated_records() -> Iterator[dict[str, Any]]:
            for record in self.store.read_records():
                if record.get("month") != month:
                    yield record

            yield {
                "month": month,
                "amount": amount
            }

        self.store.replace_records(updated_records())