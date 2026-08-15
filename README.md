# a-stock-level2

> A股L2 行情接入 SDK · 沪深十档盘口·逐笔成交·TLS长连接毫秒推送 · Python示例

官网: https://www.lovel2.site/

A股 Level-2 · 沪深两市 · 十档盘口 · 逐笔成交 · 委托队列 · TLS 长连接毫秒级推送

---

## 简介

本仓库提供 A 股 L2（沪深 Level-2）行情接入的 Python 示例代码，包含：

- 最小订阅客户端（TLS 长连接 + JSONL 输出）
- 十档买卖盘口解析示例
- 逐笔成交流式处理
- 配置校验工具

数据通过 TLS 加密长连接实时推送，深市端到端延时 <100ms，沪市 <300ms。

## 特性

- TLS 加密长连接，专属 CA 证书校验
- 断线自动重连，无需人工干预
- JSONL 流式输出，易于解析与回测
- 单账号单连接独占，防止盗用
- 全市场近 10 年历史数据归档

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

准备 `client.json`：

```json
{
  "host": "push.lovel2.site",
  "port": 8443,
  "username": "your_username",
  "password": "your_password",
  "ca_cert": "./ca.crt",
  "channels": ["market", "order", "tran"],
  "output_file": "level2.jsonl"
}
```

准备 `symbols.txt`（每行一个股票代码）：

```
600519.SH
000001.SZ
300750.SZ
```

### 3. 校验配置

```bash
python l2_client.py validate --config client.json
```

### 4. 启动订阅

```bash
python l2_client.py subscribe --config client.json
```

数据将写入 `level2.jsonl`，格式如下：

```json
{"code":"600519.SH","type":"snapshot","time":1700000000,"bids":[[1689.50,128],...],"asks":[[1689.62,56],...]}
```

## 示例：解析十档盘口

```python
from examples.orderbook import OrderBookParser

parser = OrderBookParser()

with open("level2.jsonl") as f:
    for line in f:
        msg = parser.parse(line)
        if msg.type == "snapshot":
            print(f"{msg.code} 买一 {msg.bids[0]}  卖一 {msg.asks[0]}")
```

## 协议指令

| 指令 | 功能 | 示例 |
|------|------|------|
| `validate` | 配置校验 | `l2-client validate --config client.json` |
| `subscribe` | 实时订阅 | `l2-client subscribe --config client.json` |
| `download` | 盘后下载 | `l2-client download --config client.json --output archive.l2sa.zst` |

## 数据格式

### 快照（snapshot）

```json
{
  "code": "600519.SH",
  "type": "snapshot",
  "time": 1700000000,
  "bids": [[1689.50, 128], [1689.48, 92], ...],
  "asks": [[1689.62, 56], [1689.65, 134], ...]
}
```

### 逐笔成交（trade）

```json
{
  "code": "600519.SH",
  "type": "trade",
  "time": 1700000000,
  "price": 1689.50,
  "volume": 100,
  "side": "B"
}
```

## 免责声明

本仓库仅作为 A 股 L2 行情接入技术演示与学习交流使用，不直接对外提供数据销售服务。

行情数据所有权归属相应交易所，用户应遵守相关法律法规。通过本工具接入的数据仅供量化研究与策略开发使用，不得用于非法用途。

## 联系方式

官网: https://www.lovel2.site/

技术交流请访问官网扫码加微信。

## License

MIT
