import argparse
from pathlib import Path

from .service import BudgetService


def positive_int(value: str) -> int:
    """0보다 큰 정수인지 검사합니다."""
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("정수를 입력해 주세요.")

    if number <= 0:
        raise argparse.ArgumentTypeError("1 이상의 숫자를 입력해 주세요.")

    return number


def parse_tags(value: str | None) -> list[str]:
    """쉼표로 구분된 태그를 목록으로 변환합니다."""
    if not value:
        return []

    return [
        tag.strip()
        for tag in value.split(",")
        if tag.strip()
    ]


def add_help_options(parser: argparse.ArgumentParser) -> None:
    """모든 명령어에서 도움말을 사용할 수 있도록 합니다."""
    parser.add_argument(
        "-help", "--help",
        action="help",
        help="사용 방법을 출력합니다."
    )

    parser.add_argument(
        "-h",
        action="help",
        help=argparse.SUPPRESS
    )


def build_parser() -> argparse.ArgumentParser:
    """명령어와 옵션을 설정합니다."""

    parser = argparse.ArgumentParser(
        prog="budget_app",
        description="파일 기반 콘솔 가계부",
        add_help=False
    )

    add_help_options(parser)

    parser.add_argument(
        "-data-dir",
        default="data",
        help="데이터 저장 폴더"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # 거래 추가
    add_parser = subparsers.add_parser(
        "add", add_help=False
    )
    add_help_options(add_parser)

    # 거래 목록
    list_parser = subparsers.add_parser(
        "list", add_help=False
    )
    add_help_options(list_parser)

    list_parser.add_argument(
        "-limit",
        type=positive_int,
        default=10
    )

    # 거래 검색
    search_parser = subparsers.add_parser(
        "search", add_help=False
    )
    add_help_options(search_parser)

    search_parser.add_argument("-from", "--from", dest="start_date")
    search_parser.add_argument("-to", "--to", dest="end_date")
    search_parser.add_argument("-category")
    search_parser.add_argument("-type", choices=["income", "expense"])
    search_parser.add_argument("-q")
    search_parser.add_argument("-tag")

    # 월별 요약
    summary_parser = subparsers.add_parser(
        "summary", add_help=False
    )
    add_help_options(summary_parser)

    summary_parser.add_argument("-month", required=True)
    summary_parser.add_argument(
        "-top",
        type=positive_int,
        default=3
    )

    # 거래 수정
    update_parser = subparsers.add_parser(
        "update", add_help=False
    )
    add_help_options(update_parser)

    update_parser.add_argument("-id", required=True)
    update_parser.add_argument("-date")
    update_parser.add_argument(
        "-type",
        choices=["income", "expense"]
    )
    update_parser.add_argument("-category")
    update_parser.add_argument("-amount", type=positive_int)
    update_parser.add_argument("-memo")
    update_parser.add_argument("-tags")

    # 거래 삭제
    delete_parser = subparsers.add_parser(
        "delete", add_help=False
    )
    add_help_options(delete_parser)
    delete_parser.add_argument("-id", required=True)

    # 예산 관리
    budget_parser = subparsers.add_parser(
        "budget", add_help=False
    )
    add_help_options(budget_parser)

    budget_subparsers = budget_parser.add_subparsers(
        dest="action",
        required=True
    )

    budget_set = budget_subparsers.add_parser(
        "set", add_help=False
    )
    add_help_options(budget_set)
    budget_set.add_argument("-month", required=True)
    budget_set.add_argument(
        "-amount",
        required=True,
        type=positive_int
    )

    budget_show = budget_subparsers.add_parser(
        "show", add_help=False
    )
    add_help_options(budget_show)
    budget_show.add_argument("-month", required=True)

    # 카테고리 관리
    category_parser = subparsers.add_parser(
        "category", add_help=False
    )
    add_help_options(category_parser)

    category_subparsers = category_parser.add_subparsers(
        dest="action",
        required=True
    )

    category_add = category_subparsers.add_parser(
        "add", add_help=False
    )
    add_help_options(category_add)

    category_list = category_subparsers.add_parser(
        "list", add_help=False
    )
    add_help_options(category_list)

    category_remove = category_subparsers.add_parser(
        "remove", add_help=False
    )
    add_help_options(category_remove)
    category_remove.add_argument("-name", required=True)

    # CSV 가져오기
    import_parser = subparsers.add_parser(
        "import", add_help=False
    )
    add_help_options(import_parser)

    import_parser.add_argument(
        "-from", "--from",
        dest="source",
        required=True
    )

    # CSV 내보내기
    export_parser = subparsers.add_parser(
        "export", add_help=False
    )
    add_help_options(export_parser)

    export_parser.add_argument(
        "-out", "--out",
        dest="output",
        required=True
    )
    export_parser.add_argument("-month")
    export_parser.add_argument("-from", "--from", dest="start_date")
    export_parser.add_argument("-to", "--to", dest="end_date")

    return parser


def print_transactions(records: list) -> None:
    """거래 내역을 출력합니다."""

    if not records:
        print("조회된 거래 내역이 없습니다.")
        return

    print("-" * 100)

    for item in records:
        tags = ", ".join(item.tags)

        print(
            f"{item.id} | {item.date} | "
            f"{item.type:<7} | {item.category} | "
            f"{item.amount:,}원 | {item.memo} | {tags}"
        )

    print("-" * 100)
    print(f"총 {len(records)}건")


def run_command(args: argparse.Namespace) -> None:
    """사용자가 입력한 명령어를 실행합니다."""

    service = BudgetService(Path(args.data_dir))

    # 거래 추가
    if args.command == "add":

        print("===== 거래 추가 =====")

        transaction_date = input("날짜(YYYY-MM-DD): ").strip()
        transaction_type = input(
            "타입(income/expense): "
        ).strip().lower()

        print("등록된 카테고리:", ", ".join(
            service.list_categories()
        ))

        category = input("카테고리: ").strip()

        try:
            amount = int(input("금액(양수): ").strip())
        except ValueError:
            raise ValueError("금액은 정수로 입력해야 합니다.")

        memo = input("메모(선택): ").strip()
        tags = parse_tags(
            input("태그(쉼표로 구분): ").strip()
        )

        transaction = service.add_transaction(
            transaction_type=transaction_type,
            transaction_date=transaction_date,
            category=category,
            amount=amount,
            memo=memo,
            tags=tags
        )

        print(f"[저장 완료] id={transaction.id}")

    # 거래 목록
    elif args.command == "list":

        records = service.list_transactions(args.limit)
        print_transactions(records)

    # 거래 검색
    elif args.command == "search":

        records = service.search_transactions(
            start_date=args.start_date,
            end_date=args.end_date,
            category=args.category,
            transaction_type=args.type,
            query=args.q,
            tag=args.tag
        )

        print_transactions(records)

    # 월별 요약
    elif args.command == "summary":

        result = service.get_monthly_summary(
            args.month,
            args.top
        )

        if not result["has_data"]:
            print(f"{args.month}: 데이터 없음")

        print(f"\n===== {args.month} 가계부 요약 =====")
        print(f"총 수입: {result['total_income']:,}원")
        print(f"총 지출: {result['total_expense']:,}원")
        print(f"잔액: {result['balance']:,}원")

        if result["budget"] is not None:

            print(f"예산: {result['budget']:,}원")
            print(
                f"예산 사용률: {result['usage_rate']:.1f}%"
            )

            if result["over_budget"]:
                print("[경고] 월 예산을 초과했습니다!")

        print(f"\n지출 TOP {args.top}")

        if not result["top_categories"]:
            print("지출 내역이 없습니다.")

        for index, (category, amount) in enumerate(
            result["top_categories"],
            start=1
        ):
            print(f"{index}) {category} {amount:,}원")

    # 거래 수정
    elif args.command == "update":

        if all(
            value is None
            for value in (
                args.date,
                args.type,
                args.category,
                args.amount,
                args.memo,
                args.tags
            )
        ):
            raise ValueError("수정할 항목을 하나 이상 입력해 주세요.")

        success = service.update_transaction(
            transaction_id=args.id,
            transaction_date=args.date,
            transaction_type=args.type,
            category=args.category,
            amount=args.amount,
            memo=args.memo,
            tags=(
                parse_tags(args.tags)
                if args.tags is not None
                else None
            )
        )

        if success:
            print(f"[수정 완료] id={args.id}")
        else:
            print(f"[수정 실패] 존재하지 않는 거래입니다: {args.id}")

    # 거래 삭제
    elif args.command == "delete":

        success = service.delete_transaction(args.id)

        if success:
            print(f"[삭제 완료] id={args.id}")
        else:
            print(f"[삭제 실패] 존재하지 않는 거래입니다: {args.id}")

    # 예산 관리
    elif args.command == "budget":

        if args.action == "set":

            service.set_budget(args.month, args.amount)

            print(
                f"[저장 완료] {args.month} 예산 "
                f"{args.amount:,}원"
            )

        elif args.action == "show":

            amount = service.get_budget(args.month)

            if amount is None:
                print(f"{args.month} 예산이 설정되어 있지 않습니다.")
            else:
                print(f"{args.month} 예산: {amount:,}원")

    # 카테고리 관리
    elif args.command == "category":

        if args.action == "add":

            name = input("카테고리명: ").strip()
            service.add_category(name)
            print(f"[저장 완료] category={name}")

        elif args.action == "list":

            categories = service.list_categories()

            if not categories:
                print("등록된 카테고리가 없습니다.")

            for name in categories:
                print(f"- {name}")

        elif args.action == "remove":

            success = service.remove_category(args.name)

            if success:
                print(f"[삭제 완료] category={args.name}")
            else:
                print("존재하지 않는 카테고리입니다.")

    # CSV 가져오기
    elif args.command == "import":

        imported, skipped = service.import_csv(
            Path(args.source)
        )

        print(
            f"[완료] imported={imported}, skipped={skipped}"
        )

    # CSV 내보내기
    elif args.command == "export":

        if args.month and (args.start_date or args.end_date):
            raise ValueError(
                "월 조건과 기간 조건을 동시에 사용할 수 없습니다."
            )

        if not args.month and not (
            args.start_date and args.end_date
        ):
            raise ValueError(
                "월 또는 시작 날짜와 종료 날짜를 모두 입력해야 합니다."
            )

        count = service.export_csv(
            output=Path(args.output),
            month=args.month,
            start_date=args.start_date,
            end_date=args.end_date
        )

        print(f"[완료] {args.output} ({count} records)")


def main() -> int:
    """프로그램의 시작점입니다."""

    parser = build_parser()
    args = parser.parse_args()

    try:
        run_command(args)
        return 0

    except KeyboardInterrupt:
        print("\n[안내] 사용자가 프로그램을 중단했습니다.")
        return 130

    except (ValueError, OSError, EOFError) as error:
        print(f"\n[오류] {error}")

        if "사용 중인 카테고리" in str(error):
            print(
                "[힌트] 해당 카테고리를 사용하는 거래를 "
                "먼저 수정하거나 삭제해 주세요."
            )

        elif "등록되지 않은 카테고리" in str(error):
            print(
                "[힌트] category list 명령어로 "
                "등록된 카테고리를 확인해 주세요."
            )

        else:
            print(
                "[힌트] 입력값과 저장 파일 경로를 확인해 주세요."
            )

        return 1

    except Exception as error:
        print(f"\n[오류] 예상하지 못한 문제가 발생했습니다: {error}")
        print("[힌트] 입력값과 프로그램 코드를 확인해 주세요.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


if __name__ == "__main__":
    raise SystemExit(main())