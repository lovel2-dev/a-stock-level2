# -*- coding: utf-8 -*-
"""十档盘口解析示例

用法：
    from examples.orderbook import OrderBookParser

    parser = OrderBookParser()
    with open("level2.jsonl") as f:
        for line in f:
            msg = parser.parse(line)
            if msg.type == "snapshot":
                print(f"{msg.code} 买一 {msg.bids[0]}  卖一 {msg.asks[0]}")
"""
from dataclasses import dataclass
from typing import List, Tuple
import json


@dataclass
class OrderBook:
    code: str
    type: str
    time: int
    bids: List[Tuple[float, int]]  # [(price, volume), ...]
    asks: List[Tuple[float, int]]


@dataclass
class Trade:
    code: str
    type: str
    time: int
    price: float
    volume: int
    side: str  # "B" 主动买, "S" 主动卖


class OrderBookParser:
    """Level-2 JSONL 流解析器"""

    def parse(self, line: str):
        data = json.loads(line)
        if data.get("type") == "snapshot":
            return OrderBook(
                code=data["code"],
                type="snapshot",
                time=data["time"],
                bids=[(b[0], b[1]) for b in data["bids"]],
                asks=[(a[0], a[1]) for a in data["asks"]],
            )
        elif data.get("type") == "trade":
            return Trade(
                code=data["code"],
                type="trade",
                time=data["time"],
                price=data["price"],
                volume=data["volume"],
                side=data["side"],
            )
        return None

    @staticmethod
    def format_book(book: OrderBook) -> str:
        """格式化十档盘口为表格字符串"""
        lines = [f"{book.code}  @ {book.time}"]
        lines.append("  档位    买价      量      卖价      量")
        for i in range(10):
            bid = book.bids[i] if i < len(book.bids) else ("-", 0)
            ask = book.asks[i] if i < len(book.asks) else ("-", 0)
            lines.append(f"  {i+1:2d}    {bid[0]:<8} {bid[1]:<6}  {ask[0]:<8} {ask[1]:<6}")
        return "\n".join(lines)


if __name__ == "__main__":
    # 演示：解析一条快照
    sample = '{"code":"600519.SH","type":"snapshot","time":1700000000,"bids":[[1689.50,128],[1689.48,92],[1689.45,215],[1689.42,67],[1689.40,183],[1689.38,45],[1689.35,120],[1689.32,88],[1689.30,210],[1689.28,56]],"asks":[[1689.62,56],[1689.65,134],[1689.70,88],[1689.74,201],[1689.78,45],[1689.82,98],[1689.85,150],[1689.88,75],[1689.90,180],[1689.92,42]]}'

    parser = OrderBookParser()
    book = parser.parse(sample)
    print(parser.format_book(book))
