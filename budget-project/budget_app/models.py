from dataclasses import dataclass, asdict, field
from datetime import date
from typing import Literal


# 거래 종류는 수입 또는 지출만 허용
TransactionType = Literal["income", "expense"]


@dataclass
class Transaction:
    """가계부 거래 정보를 저장하는 데이터 클래스"""

    id: str
    type: TransactionType
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """거래 데이터의 입력값을 검증합니다."""

        # 거래 ID 확인
        if not self.id.strip():
            raise ValueError("거래 ID를 입력해야 합니다.")

        # 거래 종류 확인
        if self.type not in ("income", "expense"):
            raise ValueError("거래 종류는 income 또는 expense만 가능합니다.")

        # 날짜 형식 확인
        try:
            parsed_date = date.fromisoformat(self.date)
            if parsed_date.isoformat() != self.date:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("날짜는 YYYY-MM-DD 형식으로 입력해야 합니다.")

        # 금액 확인
        if isinstance(self.amount, bool) or not isinstance(self.amount, int):
            raise ValueError("금액은 정수로 입력해야 합니다.")

        if self.amount <= 0:
            raise ValueError("금액은 0보다 커야 합니다.")

        # 카테고리 확인
        if not self.category.strip():
            raise ValueError("카테고리를 입력해야 합니다.")

        # 태그 확인
        if not isinstance(self.tags, list):
            raise ValueError("태그는 목록 형태로 입력해야 합니다.")

        if not all(isinstance(tag, str) for tag in self.tags):
            raise ValueError("태그는 문자열이어야 합니다.")

        self.tags = [
            tag.strip() for tag in self.tags if tag.strip()
        ]

    def to_dict(self) -> dict[str, object]:
        """거래 데이터를 딕셔너리로 변환합니다."""
        return asdict(self)