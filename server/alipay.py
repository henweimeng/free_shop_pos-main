import json
import time
import base64
import uuid
from urllib.parse import urlencode
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from fastapi import HTTPException
import httpx

from config import settings


class Alipay:
    GATEWAY = "https://openapi.alipay.com/gateway.do"
    SANDBOX_GATEWAY = "https://openapi-sandbox.dl.alipaydev.com/gateway.do"

    def __init__(self):
        self.app_id = settings.ALIPAY_APP_ID
        self.private_key_pem = settings.ALIPAY_PRIVATE_KEY
        self.public_key_pem = settings.ALIPAY_PUBLIC_KEY

    def _sign(self, params: dict) -> dict:
        sorted_keys = sorted(params.keys())
        string_to_sign = "&".join([f"{k}={params[k]}" for k in sorted_keys])

        private_key = serialization.load_pem_private_key(
            self.private_key_pem.encode("utf-8"), password=None
        )
        signature = private_key.sign(
            string_to_sign.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        params["sign"] = base64.b64encode(signature).decode("utf-8")
        return params

    def _verify_sign(self, params: dict) -> bool:
        try:
            sign = params.pop("sign", None)
            if not sign:
                return False
            sorted_keys = sorted(k for k in params.keys() if k != "sign_type")
            string_to_sign = "&".join([f"{k}={params[k]}" for k in sorted_keys])

            public_key = serialization.load_pem_public_key(
                self.public_key_pem.encode("utf-8")
            )
            public_key.verify(
                base64.b64decode(sign),
                string_to_sign.encode("utf-8"),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception as e:
            print(f"支付宝验签失败: {e}")
            return False

    async def native_pay(
        self, order_no: str, amount: float, subject: str = "便利店收银"
    ) -> dict:
        if not self.app_id:
            raise HTTPException(
                status_code=500,
                detail="支付宝未配置：请设置 ALIPAY_APP_ID",
            )

        params = {
            "app_id": self.app_id,
            "method": "alipay.trade.precreate",
            "format": "JSON",
            "charset": "UTF-8",
            "sign_type": "RSA2",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
            "notify_url": settings.ALIPAY_NOTIFY_URL,
            "biz_content": json.dumps(
                {
                    "out_trade_no": order_no,
                    "total_amount": f"{amount:.2f}",
                    "subject": subject,
                    "timeout_express": "15m",
                },
                ensure_ascii=False,
            ),
        }

        signed_params = self._sign(params)

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self.GATEWAY,
                data=urlencode(signed_params).encode("utf-8"),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

            data = resp.json()
            result = data.get("alipay_trade_precreate_response", {})

            if result.get("code") == "10000":
                return {
                    "qr_code": result["qr_code"],
                    "order_no": order_no,
                }
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"支付宝下单失败: {result.get('sub_msg', result.get('msg'))}",
                )

    async def query_order(self, order_no: str) -> dict:
        if not self.app_id:
            raise HTTPException(status_code=500, detail="支付宝未配置")

        params = {
            "app_id": self.app_id,
            "method": "alipay.trade.query",
            "format": "JSON",
            "charset": "UTF-8",
            "sign_type": "RSA2",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
            "biz_content": json.dumps({"out_trade_no": order_no}),
        }

        signed_params = self._sign(params)

        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                self.GATEWAY,
                data=urlencode(signed_params).encode("utf-8"),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )

            data = resp.json()
            result = data.get("alipay_trade_query_response", {})

            trade_status = result.get("trade_status", "")
            trade_state_map = {
                "TRADE_SUCCESS": "SUCCESS",
                "TRADE_FINISHED": "SUCCESS",
                "WAIT_BUYER_PAY": "NOTPAY",
                "TRADE_CLOSED": "CLOSED",
            }

            return {
                "trade_state": trade_state_map.get(trade_status, trade_status or "UNKNOWN"),
                "trade_state_desc": trade_status,
                "trade_no": result.get("trade_no"),
            }


alipay_instance = Alipay()