import json
import time
import uuid
import base64
import hashlib
import os
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import HTTPException
import httpx

from config import settings


class WechatPay:
    BASE_URL = "https://api.mch.weixin.qq.com"

    def __init__(self):
        self.appid = settings.WECHAT_APPID
        self.mch_id = settings.WECHAT_MCH_ID
        self.api_v3_key = settings.WECHAT_API_V3_KEY
        self.serial_no = settings.WECHAT_CERT_SERIAL_NO
        self.private_key = self._load_private_key()
        self.platform_cert = None

    def _load_private_key(self):
        key_path = settings.WECHAT_PRIVATE_KEY_PATH
        if not os.path.exists(key_path):
            import os
            os.makedirs(os.path.dirname(key_path), exist_ok=True)
            raise FileNotFoundError(
                f"微信商户私钥文件不存在: {key_path}\n"
                "请下载 apiclient_key.pem 放到 server/certs/ 目录下，"
                "或设置环境变量 WECHAT_PRIVATE_KEY_PATH"
            )
        with open(key_path, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)

    def _sign(self, method: str, url_path: str, body: str = "") -> str:
        timestamp = str(int(time.time()))
        nonce_str = uuid.uuid4().hex
        message = f"{method}\n{url_path}\n{timestamp}\n{nonce_str}\n{body}\n"

        signature = self.private_key.sign(
            message.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        signature_b64 = base64.b64encode(signature).decode("utf-8")

        return (
            f'WECHATPAY2-SHA256-RSA2048 '
            f'mchid="{self.mch_id}",'
            f'nonce_str="{nonce_str}",'
            f'signature="{signature_b64}",'
            f'timestamp="{timestamp}",'
            f'serial_no="{self.serial_no}"'
        )

    async def native_pay(
        self, order_no: str, amount: float, description: str = "便利店收银"
    ) -> dict:
        if not self.mch_id or not self.appid:
            raise HTTPException(
                status_code=500,
                detail="微信支付未配置：请设置 WECHAT_MCH_ID 和 WECHAT_APPID",
            )

        url_path = "/v3/pay/transactions/native"
        payload = {
            "appid": self.appid,
            "mchid": self.mch_id,
            "description": description,
            "out_trade_no": order_no,
            "notify_url": settings.WECHAT_NOTIFY_URL,
            "amount": {
                "total": int(round(amount * 100)),
                "currency": "CNY",
            },
        }

        body_str = json.dumps(payload, ensure_ascii=False)
        authorization = self._sign("POST", url_path, body_str)

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                f"{self.BASE_URL}{url_path}",
                content=body_str.encode("utf-8"),
                headers={
                    "Authorization": authorization,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
            )

            if resp.status_code == 200:
                data = resp.json()
                return {"code_url": data["code_url"], "order_no": order_no}
            else:
                err = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"message": resp.text}
                raise HTTPException(
                    status_code=400,
                    detail=f"微信下单失败: {err.get('message', resp.text)}",
                )

    async def query_order(self, order_no: str) -> dict:
        if not self.mch_id:
            raise HTTPException(status_code=500, detail="微信支付未配置")

        url_path = f"/v3/pay/transactions/out-trade-no/{order_no}?mchid={self.mch_id}"
        authorization = self._sign("GET", url_path, "")

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{self.BASE_URL}{url_path}",
                headers={
                    "Authorization": authorization,
                    "Accept": "application/json",
                },
            )

            if resp.status_code == 200:
                data = resp.json()
                return {
                    "trade_state": data.get("trade_state"),
                    "trade_state_desc": data.get("trade_state_desc"),
                    "transaction_id": data.get("transaction_id"),
                }
            elif resp.status_code == 404:
                return {"trade_state": "NOTEXIST", "trade_state_desc": "订单不存在"}
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"微信查单失败: {resp.text}",
                )

    def verify_notify_signature(
        self, timestamp: str, nonce: str, body: str, signature: str, serial: str
    ) -> bool:
        cert_path = settings.WECHAT_PLATFORM_CERT_PATH
        try:
            import os
            if not os.path.exists(cert_path):
                return False
            with open(cert_path, "rb") as f:
                cert = serialization.load_pem_x509_certificate(f.read())
            pubkey = cert.public_key()
            message = f"{timestamp}\n{nonce}\n{body}\n"
            pubkey.verify(
                base64.b64decode(signature),
                message.encode("utf-8"),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception as e:
            print(f"微信通知验签失败: {e}")
            return False

    def decrypt_notify_resource(self, nonce: str, ciphertext: str, associated_data: str) -> dict:
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            key = self.api_v3_key.encode("utf-8") if isinstance(self.api_v3_key, str) else self.api_v3_key
            aesgcm = AESGCM(key)
            decoded = base64.b64decode(ciphertext)
            plaintext = aesgcm.decrypt(
                nonce.encode("utf-8"), decoded, associated_data.encode("utf-8")
            )
            return json.loads(plaintext.decode("utf-8"))
        except Exception as e:
            print(f"解密微信通知失败: {e}")
            return {}


import os