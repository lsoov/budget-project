import csv
import heapq

from datetime import date, datetime
from pathlib import Path
from typing import Any

from .models import Transaction
from .repository import (
    TransactionRepository,
    CategoryRepository,
    BudgetRepository,
)
from .decorators import configure_logging, log_execution


class BudgetService:
    """가계부의 핵심 기능을 담당하는 서비스 클래스."""

    DEFAULT_CATEGORIES = [
        "food",
        "transport",
        "rent",
        "shopping",
        "salary",
        "allowance",
        "health",
        "etc",
    ]

    def __init__(self, data_dir: Path = Path("data")) -> None:

        self.data_dir = data_dir

        # 로그 설정
        configure_logging(data_dir / "app.log")

        # 저장소 연결
        self.transactions = TransactionRepository(
            data_dir / "transactions.jsonl"
        )

        self.categories = CategoryRepository(
            data_dir / "categories.jsonl"
        )

        self.budgets = BudgetRepository(
            data_dir / "budgets.jsonl"
        )

        # 카테고리가 비어 있으면 기본값 생성
        if not self.categories.list_all():
            for name in self.DEFAULT_CATEGORIES:
                self.categories.add(name)

    # 날짜 검증
    @staticmethod
    def validate_date(value: str) -> None:

        try:
            parsed = date.fromisoformat(value)

            if parsed.isoformat() != value:
                raise ValueError

        except (ValueError, TypeError):
            raise ValueError(
                "날짜는 YYYY-MM-DD 형식으로 입력해야 합니다."
            )

    # 월 검증
    @staticmethod
    def validate_month(value: str) -> None:

        try:
            parsed = datetime.strptime(value, "%Y-%m")

            if parsed.strftime("%Y-%m") != value:
                raise ValueError

        except (ValueError, TypeError):
            raise ValueError(
                "월은 YYYY-MM 형식으로 입력해야 합니다."
            )

    # 카테고리 확인
    def find_category(self, name: str) -> str:

        for category in self.categories.list_all():

            if category.casefold() == name.strip().casefold():
                return category

        raise ValueError(
            f"등록되지 않은 카테고리입니다: {name}"
        )

    # 거래 ID 생성
    def generate_id(self) -> str:

        max_id = 0

        for transaction in self.transactions.iter_all():

            try:
                number = int(
                    transaction.id.replace("TX-", "")
                )

                max_id = max(max_id, number)

            except ValueError:
                continue

        return f"TX-{max_id + 1:06d}"

    # 거래 추가
    @log_execution
    def add_transaction(
        self,
        transaction_type: str,
        transaction_date: str,
        category: str,
        amount: int,
        memo: str = "",
        tags: list[str] | None = None,
    ) -> Transaction:

        self.validate_date(transaction_date)

        if transaction_type not in ("income", "expense"):
            raise ValueError(
                "타입은 income 또는 expense만 가능합니다."
            )

        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("금액은 양의 정수로 입력해야 합니다.")

        category = self.find_category(category)

        transaction = Transaction(
            id=self.generate_id(),
            type=transaction_type,
            date=transaction_date,
            amount=amount,
            category=category,
            memo=memo,
            tags=tags or [],
        )

        self.transactions.add(transaction)

        return transaction

    # 거래 목록 조회
    @log_execution
    def list_transactions(
        self,
        limit: int | None = 10
    ) -> list[Transaction]:

        if limit is not None and limit <= 0:
            raise ValueError("조회 개수는 1 이상이어야 합니다.")

        records = self.transactions.iter_all()

        if limit is None:
            result = list(records)
            result.sort(
                key=lambda item: (item.date, item.id),
                reverse=True
            )
            return result

        return heapq.nlargest(
            limit,
            records,
            key=lambda item: (item.date, item.id)
        )

    # 거래 검색
    @log_execution
    def search_transactions(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        category: str | None = None,
        transaction_type: str | None = None,
        query: str | None = None,
        tag: str | None = None,
    ) -> list[Transaction]:

        if start_date:
            self.validate_date(start_date)

        if end_date:
            self.validate_date(end_date)

        if start_date and end_date and start_date > end_date:
            raise ValueError("시작 날짜가 종료 날짜보다 늦습니다.")

        if transaction_type and transaction_type not in (
            "income", "expense"
        ):
            raise ValueError("타입은 income 또는 expense만 가능합니다.")

        result = []

        for transaction in self.transactions.iter_all():

            if start_date and transaction.date < start_date:
                continue

            if end_date and transaction.date > end_date:
                continue

            if category and (
                transaction.category.casefold()
                != category.casefold()
            ):
                continue

            if transaction_type and transaction.type != transaction_type:
                continue

            if query and query.casefold() not in transaction.memo.casefold():
                continue

            if tag and not any(
                tag.casefold() == item.casefold()
                for item in transaction.tags
            ):
                continue

            result.append(transaction)

        result.sort(
            key=lambda item: (item.date, item.id),
            reverse=True
        )

        return result

    # 거래 수정
    @log_execution
    def update_transaction(
        self,
        transaction_id: str,
        transaction_date: str | None = None,
        transaction_type: str | None = None,
        category: str | None = None,
        amount: int | None = None,
        memo: str | None = None,
        tags: list[str] | None = None,
    ) -> bool:

        old = self.transactions.get_by_id(transaction_id)

        if old is None:
            return False

        new_date = transaction_date or old.date
        new_type = transaction_type or old.type
        new_category = (
            self.find_category(category) if category else old.category
        )
        new_amount = old.amount if amount is None else amount
        new_memo = old.memo if memo is None else memo
        new_tags = old.tags if tags is None else tags

        self.validate_date(new_date)

        updated = Transaction(
            id=old.id,
            type=new_type,
            date=new_date,
            amount=new_amount,
            category=new_category,
            memo=new_memo,
            tags=new_tags,
        )

        return self.transactions.update(updated)

    # 거래 삭제
    @log_execution
    def delete_transaction(self, transaction_id: str) -> bool:

        return self.transactions.delete(transaction_id)

    # 월별 요약
    @log_execution
    def get_monthly_summary(
        self,
        month: str,
        top: int = 3
    ) -> dict[str, Any]:

        self.validate_month(month)

        if top <= 0:
            raise ValueError("TOP 개수는 1 이상이어야 합니다.")

        monthly_records = [
            transaction
            for transaction in self.transactions.iter_all()
            if transaction.date.startswith(month)
        ]

        total_income = sum(
            item.amount
            for item in monthly_records
            if item.type == "income"
        )

        total_expense = sum(
            item.amount
            for item in monthly_records
            if item.type == "expense"
        )

        category_expenses: dict[str, int] = {}

        for item in monthly_records:

            if item.type == "expense":

                category_expenses[item.category] = (
                    category_expenses.get(item.category, 0)
                    + item.amount
                )

        top_categories = sorted(
            category_expenses.items(),
            key=lambda item: (-item[1], item[0])
        )[:top]

        budget = self.budgets.get_amount(month)

        usage_rate = (
            total_expense / budget * 100
            if budget is not None
            else None
        )

        return {
            "month": month,
            "has_data": bool(monthly_records),
            "count": len(monthly_records),
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": total_income - total_expense,
            "top_categories": top_categories,
            "budget": budget,
            "usage_rate": usage_rate,
            "over_budget": (
                budget is not None and total_expense > budget
            ),
        }

    # 예산 설정
    @log_execution
    def set_budget(self, month: str, amount: int) -> None:

        self.validate_month(month)

        self.budgets.set_amount(month, amount)

    # 예산 조회
    def get_budget(self, month: str) -> int | None:

        return self.budgets.get_amount(month)

    # 카테고리 목록
    def list_categories(self) -> list[str]:

        return self.categories.list_all()

    # 카테고리 추가
    @log_execution
    def add_category(self, name: str) -> None:

        self.categories.add(name)

    # 카테고리 삭제
    @log_execution
    def remove_category(self, name: str) -> bool:

        if not any(
            item.casefold() == name.casefold()
            for item in self.categories.list_all()
        ):
            return False

        # 사용 중인 카테고리는 삭제 금지
        for transaction in self.transactions.iter_all():

            if transaction.category.casefold() == name.casefold():
                raise ValueError(
                    "사용 중인 카테고리는 삭제할 수 없습니다."
                )

        return self.categories.remove(name)

    # CSV 가져오기
    @log_execution
    def import_csv(self, source: Path) -> tuple[int, int]:

        if not source.exists():
            raise ValueError("가져올 CSV 파일이 존재하지 않습니다.")

        imported = 0
        skipped = 0

        required_columns = {
            "date", "type", "category", "amount"
        }

        try:
            with source.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                reader = csv.DictReader(file)

                if reader.fieldnames is None:
                    raise ValueError("CSV 파일에 헤더가 없습니다.")

                if not required_columns.issubset(reader.fieldnames):
                    raise ValueError(
                        "CSV 필수 항목은 date, type, category, amount입니다."
                    )

                for row in reader:

                    try:
                        amount = int(row["amount"])

                        tags = [
                            item.strip()
                            for item in (row.get("tags") or "").split(",")
                            if item.strip()
                        ]

                        self.add_transaction(
                            transaction_type=row["type"].strip(),
                            transaction_date=row["date"].strip(),
                            category=row["category"].strip(),
                            amount=amount,
                            memo=(row.get("memo") or "").strip(),
                            tags=tags,
                        )

                        imported += 1

                    except (ValueError, TypeError, KeyError):
                        skipped += 1

        except UnicodeDecodeError as error:
            raise ValueError(
                "CSV 파일은 UTF-8 형식이어야 합니다."
            ) from error

        return imported, skipped

    # CSV 내보내기
    @log_execution
    def export_csv(
        self,
        output: Path,
        month: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> int:

        if month:
            if start_date or end_date:
                raise ValueError(
                    "월 조건과 기간 조건을 동시에 사용할 수 없습니다."
                )

            self.validate_month(month)

            records = [
                item
                for item in self.transactions.iter_all()
                if item.date.startswith(month)
            ]

        else:
            if not start_date or not end_date:
                raise ValueError(
                    "월 또는 시작일과 종료일을 입력해야 합니다."
                )

            records = self.search_transactions(
                start_date=start_date,
                end_date=end_date
            )

        output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output.open(
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "date",
                    "type",
                    "category",
                    "amount",
                    "memo",
                    "tags",
                ]
            )

            writer.writeheader()

            for item in records:

                writer.writerow({
                    "date": item.date,
                    "type": item.type,
                    "category": item.category,
                    "amount": item.amount,
                    "memo": item.memo,
                    "tags": ",".join(item.tags),
                })

        return len(records)