import json
import time
import uuid
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import settings
from wechat_pay import WechatPay
from alipay import Alipay

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="POS 收银系统支付后端 - 支持微信 Native 扫码支付 & 支付宝 Native 扫码支付",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

wechat = WechatPay()
alipay = Alipay()

orders_db: dict[str, dict] = {}


class CreateOrderRequest(BaseModel):
    pay_type: str = Field(..., description="wechat | alipay")
    order_no: Optional[str] = Field(default=None, description="可选，不传则自动生成")
    amount: float = Field(..., gt=0, description="金额（元）")
    description: str = Field(default="便利店收银", description="订单描述")


class QueryOrderResponse(BaseModel):
    order_no: str
    pay_type: str
    amount: float
    trade_state: str
    trade_state_desc: str
    paid: bool
    transaction_id: Optional[str] = None
    created_at: str


@app.get("/")
async def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "endpoints": {
            "wechat_create": "POST /api/payment/wechat/create",
            "wechat_query": "GET  /api/payment/wechat/query/{order_no}",
            "wechat_notify": "POST /api/payment/wechat/notify",
            "alipay_create": "POST /api/payment/alipay/create",
            "alipay_query": "GET  /api/payment/alipay/query/{order_no}",
            "alipay_notify": "POST /api/payment/alipay/notify",
            "generic_create": "POST /api/payment/create  (自动选择)",
        },
    }


@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.post("/api/payment/create")
async def create_payment_order(req: CreateOrderRequest):
    order_no = req.order_no or f"POS{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"

    orders_db[order_no] = {
        "order_no": order_no,
        "pay_type": req.pay_type,
        "amount": req.amount,
        "description": req.description,
        "status": "PENDING",
        "paid": False,
        "transaction_id": None,
        "created_at": datetime.now().isoformat(),
    }

    if req.pay_type == "wechat":
        result = await wechat.native_pay(order_no, req.amount, req.description)
        return {
            "success": True,
            "pay_type": "wechat",
            "order_no": order_no,
            "qr_code_url": result["code_url"],
            "expire_seconds": 600,
        }
    elif req.pay_type == "alipay":
        result = await alipay.native_pay(order_no, req.amount, req.description)
        return {
            "success": True,
            "pay_type": "alipay",
            "order_no": order_no,
            "qr_code_url": result["qr_code"],
            "expire_seconds": 900,
        }
    else:
        raise HTTPException(status_code=400, detail=f"不支持的支付类型: {req.pay_type}")


@app.post("/api/payment/wechat/create")
async def wechat_create(order_no: Optional[str] = None, amount: float = Body(..., embed=True), description: str = "便利店收银"):
    return await create_payment_order(
        CreateOrderRequest(pay_type="wechat", order_no=order_no, amount=amount, description=description)
    )


@app.post("/api/payment/alipay/create")
async def alipay_create(order_no: Optional[str] = None, amount: float = Body(..., embed=True), description: str = "便利店收银"):
    return await create_payment_order(
        CreateOrderRequest(pay_type="alipay", order_no=order_no, amount=amount, description=description)
    )


@app.get("/api/payment/query/{order_no}", response_model=QueryOrderResponse)
async def query_any_order(order_no: str):
    local = orders_db.get(order_no)
    if not local:
        raise HTTPException(status_code=404, detail="订单不存在")

    if local["paid"]:
        return QueryOrderResponse(
            order_no=local["order_no"],
            pay_type=local["pay_type"],
            amount=local["amount"],
            trade_state="SUCCESS",
            trade_state_desc="支付成功",
            paid=True,
            transaction_id=local["transaction_id"],
            created_at=local["created_at"],
        )

    if local["pay_type"] == "wechat":
        result = await wechat.query_order(order_no)
    elif local["pay_type"] == "alipay":
        result = await alipay.query_order(order_no)
    else:
        raise HTTPException(status_code=400, detail="未知支付类型")

    paid = result["trade_state"] == "SUCCESS"
    if paid:
        local["paid"] = True
        local["status"] = "PAID"
        local["transaction_id"] = result.get("transaction_id") or result.get("trade_no")

    return QueryOrderResponse(
        order_no=local["order_no"],
        pay_type=local["pay_type"],
        amount=local["amount"],
        trade_state=result["trade_state"],
        trade_state_desc=result["trade_state_desc"],
        paid=paid,
        transaction_id=result.get("transaction_id") or result.get("trade_no"),
        created_at=local["created_at"],
    )


@app.get("/api/payment/wechat/query/{order_no}")
async def wechat_query(order_no: str):
    return await query_any_order(order_no)


@app.get("/api/payment/alipay/query/{order_no}")
async def alipay_query(order_no: str):
    return await query_any_order(order_no)


@app.post("/api/payment/wechat/notify")
async def wechat_notify(request: Request):
    try:
        headers = dict(request.headers)
        body_bytes = await request.body()
        body_str = body_bytes.decode("utf-8")

        timestamp = headers.get("Wechatpay-Timestamp", "")
        nonce = headers.get("Wechatpay-Nonce", "")
        signature = headers.get("Wechatpay-Signature", "")
        serial = headers.get("Wechatpay-Serial", "")

        if wechat.verify_notify_signature(timestamp, nonce, body_str, signature, serial):
            data = json.loads(body_str)
            resource = data.get("resource", {})
            plain = wechat.decrypt_notify_resource(
                resource.get("nonce", ""),
                resource.get("ciphertext", ""),
                resource.get("associated_data", ""),
            )

            if plain.get("trade_state") == "SUCCESS":
                out_trade_no = plain.get("out_trade_no")
                transaction_id = plain.get("transaction_id")
                if out_trade_no in orders_db:
                    orders_db[out_trade_no]["paid"] = True
                    orders_db[out_trade_no]["status"] = "PAID"
                    orders_db[out_trade_no]["transaction_id"] = transaction_id
                    print(f"[微信回调] 订单 {out_trade_no} 支付成功 transaction={transaction_id}")

        return {"code": "SUCCESS", "message": "成功"}
    except Exception as e:
        print(f"微信回调处理异常: {e}")
        return {"code": "FAIL", "message": str(e)}


@app.post("/api/payment/alipay/notify")
async def alipay_notify(request: Request):
    try:
        data = await request.form()
        params = dict(data)

        if alipay._verify_sign(params):
            order_no = params.get("out_trade_no")
            trade_status = params.get("trade_status")
            trade_no = params.get("trade_no")

            if order_no in orders_db and trade_status in ("TRADE_SUCCESS", "TRADE_FINISHED"):
                orders_db[order_no]["paid"] = True
                orders_db[order_no]["status"] = "PAID"
                orders_db[order_no]["transaction_id"] = trade_no
                print(f"[支付宝回调] 订单 {order_no} 支付成功 trade_no={trade_no}")

        return "success"
    except Exception as e:
        print(f"支付宝回调处理异常: {e}")
        return "fail"


if __name__ == "__main__":
    import uvicorn

    print(f"""
╔══════════════════════════════════════════════╗
║  {settings.PROJECT_NAME}                       ║
║  启动中...                                      ║
║                                                ║
║  API 文档: http://{settings.HOST}:{settings.PORT}/docs      ║
║  健康检查: http://{settings.HOST}:{settings.PORT}/health    ║
╚══════════════════════════════════════════════╝
""")
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)