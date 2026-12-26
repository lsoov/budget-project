import logging
import time

from functools import wraps
from pathlib import Path
from typing import Callable, ParamSpec, TypeVar


# 함수의 매개변수와 반환값 타입을 유지하기 위한 설정
P = ParamSpec("P")
R = TypeVar("R")


# 가계부 프로그램의 로그 관리
logger = logging.getLogger("budget_app")


def configure_logging(
    log_path: Path = Path("data/app.log")
) -> None:
    """프로그램 실행 기록을 파일에 저장합니다."""

    log_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        filename=str(log_path),
        encoding="utf-8"
    )


def log_execution(
    func: Callable[P, R]
) -> Callable[P, R]:
    """함수의 실행 기록과 실행 시간을 측정하는 데코레이터."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:

        # 실행 시작 시간
        start_time = time.perf_counter()

        logger.info("실행 시작: %s", func.__name__)

        try:
            result = func(*args, **kwargs)

            logger.info("실행 성공: %s", func.__name__)

            return result

        except Exception:
            logger.exception(
                "실행 실패: %s",
                func.__name__
            )
            raise

        finally:
            # 실행 종료 시간 및 총 소요 시간
            elapsed_time = time.perf_counter() - start_time

            logger.info(
                "실행 시간: %s (%.4f초)",
                func.__name__,
                elapsed_time
            )

    return wrapper