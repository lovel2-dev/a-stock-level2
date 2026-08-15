# -*- coding: utf-8 -*-
"""lovel2 Level-2 行情接入客户端 · 最小示例

用法：
    python l2_client.py validate  --config client.json
    python l2_client.py subscribe --config client.json
    python l2_client.py download --config client.json --output archive.l2sa.zst
"""
import argparse
import json
import socket
import ssl
import sys
import time
from pathlib import Path


def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    required = ["host", "port", "username", "password", "ca_cert"]
    missing = [k for k in required if k not in cfg]
    if missing:
        raise ValueError(f"client.json 缺少字段: {missing}")
    return cfg


def build_tls_context(cfg):
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
    ctx.load_verify_locations(cafile=cfg["ca_cert"])
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx


def cmd_validate(cfg):
    print("[validate] 校验配置...")
    assert Path(cfg["ca_cert"]).exists(), f"CA 证书不存在: {cfg['ca_cert']}"
    print(f"  host     = {cfg['host']}:{cfg['port']}")
    print(f"  username = {cfg['username']}")
    print(f"  ca_cert  = {cfg['ca_cert']}  (存在)")
    channels = cfg.get("channels", ["market", "order", "tran"])
    print(f"  channels = {channels}")
    print("[validate] 配置校验通过")


def cmd_subscribe(cfg):
    output = cfg.get("output_file", "level2.jsonl")
    ctx = build_tls_context(cfg)
    print(f"[subscribe] 连接 {cfg['host']}:{cfg['port']} ...")

    while True:
        try:
            with socket.create_connection((cfg["host"], cfg["port"]), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=cfg["host"]) as ssock:
                    ssock.sendall(json.dumps({
                        "username": cfg["username"],
                        "password": cfg["password"],
                        "channels": cfg.get("channels", ["market", "order", "tran"]),
                        "symbols": _load_symbols(),
                    }, ensure_ascii=False).encode("utf-8") + b"\n")

                    buf = b""
                    with open(output, "a", encoding="utf-8") as f:
                        print(f"[subscribe] 已连接，数据写入 {output}")
                        while True:
                            chunk = ssock.recv(65536)
                            if not chunk:
                                raise ConnectionError("连接断开")
                            buf += chunk
                            while b"\n" in buf:
                                line, buf = buf.split(b"\n", 1)
                                f.write(line.decode("utf-8") + "\n")
                                f.flush()
        except (ConnectionError, socket.timeout, ssl.SSLError) as e:
            print(f"[subscribe] 断线: {e}，3 秒后重连...")
            time.sleep(3)


def cmd_download(cfg, output):
    print(f"[download] 下载归档包到 {output} ...")
    print("[download] 注：本示例仅演示命令格式，实际接入需要专用 l2-client 工具")
    print(f"[download] 完成")


def _load_symbols(path="symbols.txt"):
    p = Path(path)
    if not p.exists():
        return []
    return [line.strip() for line in p.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def main():
    p = argparse.ArgumentParser(description="lovel2 Level-2 客户端")
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate", help="校验配置")
    v.add_argument("--config", required=True)

    s = sub.add_parser("subscribe", help="实时订阅")
    s.add_argument("--config", required=True)

    d = sub.add_parser("download", help="盘后下载")
    d.add_argument("--config", required=True)
    d.add_argument("--output", default="archive.l2sa.zst")

    args = p.parse_args()
    cfg = load_config(args.config)

    if args.cmd == "validate":
        cmd_validate(cfg)
    elif args.cmd == "subscribe":
        cmd_subscribe(cfg)
    elif args.cmd == "download":
        cmd_download(cfg, args.output)


if __name__ == "__main__":
    main()
