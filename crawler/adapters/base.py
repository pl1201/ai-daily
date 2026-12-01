"""Interface chung của adapter. Template để thêm nguồn mới: copy hackernews.py và sửa."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from datetime import datetime

import httpx

from crawler.models import Item


class Adapter(ABC):
    """Một nguồn dữ liệu. `fetch` trả Item với score=0 (pipeline sẽ xếp hạng)."""

    #: khóa trong config/sources.yaml và trong `sources` của file ngày
    name: str

    def __init__(
        self,
        config: dict,
        *,
        retries: int = 3,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.config = config
        self.retries = retries
        self.sleep = sleep

    @abstractmethod
    def fetch(self, client: httpx.Client, now: datetime) -> list[Item]:
        """Lấy item. Ném FetchError nếu hỏng; runner sẽ bắt và đánh dấu nguồn lỗi."""
