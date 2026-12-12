"""一次性诊断脚本：只用已有 token 试探登录，不启动 notify 服务、不触发 OTP。
失败不会删除 .mi.token 原件（token_store 指向副本）。用完可删。
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import config  # noqa: E402
from miservice import MiAccount, MiNAService  # noqa: E402


async def no_otp(method):
    raise RuntimeError(f"probe: OTP required ({method}), abort without consuming a code")


async def main():
    probe_path = ".mi.token.probe"
    account = MiAccount(None, config.MI_USER, config.MI_PASS,
                        token_store=probe_path, otp_callback=no_otp)
    tok = await account.token_store.load_token()
    print("token 文件存在:", bool(tok))
    if tok:
        print("字段:", {k: ("<hidden>" if k == "passToken" else (v if k != "micoapi" else "<hidden>")) for k, v in tok.items()})
        account.token = tok
    ok = await account.login("micoapi")
    print("login 结果:", ok)
    if not ok:
        print("错误:", account._login_error)
        return
    svc = MiNAService(account)
    ds = await svc.device_list(master=1)
    print("设备数:", len(ds))
    for d in ds:
        print("  -", d.get("name"), d.get("deviceID"), d.get("model"))


asyncio.run(main())
