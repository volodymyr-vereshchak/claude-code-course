"""Пул соединений к SQLite.

Пул нужен, чтобы ограничить число одновременных соединений и
воспроизвести поведение «настоящей» БД под нагрузкой.
"""

from __future__ import annotations

import queue
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager


class PoolTimeoutError(RuntimeError):
    """Не удалось получить соединение из пула за отведённое время."""


class ConnectionPool:
    def __init__(self, dsn: str, size: int = 5, timeout: float = 2.0) -> None:
        self._timeout = timeout
        self._size = size
        self._pool: queue.Queue[sqlite3.Connection] = queue.Queue(maxsize=size)
        for _ in range(size):
            conn = sqlite3.connect(dsn, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self._pool.put(conn)

    @property
    def size(self) -> int:
        return self._size

    def available(self) -> int:
        return self._pool.qsize()

    def acquire(self) -> sqlite3.Connection:
        try:
            return self._pool.get(timeout=self._timeout)
        except queue.Empty as exc:
            raise PoolTimeoutError(
                f"pool timeout: no free connection after {self._timeout}s (size={self._size})"
            ) from exc

    def release(self, conn: sqlite3.Connection) -> None:
        self._pool.put(conn)

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        conn = self.acquire()
        try:
            yield conn
        finally:
            self.release(conn)

    def close(self) -> None:
        while not self._pool.empty():
            self._pool.get_nowait().close()
