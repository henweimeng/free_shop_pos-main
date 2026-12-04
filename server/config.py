import os

class Settings:
    PROJECT_NAME = "POS Payment Server"
    VERSION = "1.0.0"
    DEBUG = True
    HOST = "0.0.0.0"
    PORT = int(os.getenv("PORT", 8001))

    WECHAT_APPID = os.getenv("WECHAT_APPID", "")
    WECHAT_MCH_ID = os.getenv("WECHAT_MCH_ID", "")
    WECHAT_API_V3_KEY = os.getenv("WECHAT_API_V3_KEY", "")
    WECHAT_CERT_SERIAL_NO = os.getenv("WECHAT_CERT_SERIAL_NO", "")
    WECHAT_PRIVATE_KEY_PATH = os.getenv(
        "WECHAT_PRIVATE_KEY_PATH",
        os.path.join(os.path.dirname(__file__), "certs", "wechat_apiclient_key.pem"),
    )
    WECHAT_PLATFORM_CERT_PATH = os.getenv(
        "WECHAT_PLATFORM_CERT_PATH",
        os.path.join(os.path.dirname(__file__), "certs", "wechat_platform_cert.pem"),
    )
    WECHAT_NOTIFY_URL = os.getenv(
        "WECHAT_NOTIFY_URL", "https://your-domain.com/api/payment/wechat/notify"
    )

    ALIPAY_APP_ID = os.getenv("ALIPAY_APP_ID", "")
    ALIPAY_PRIVATE_KEY = os.getenv("ALIPAY_PRIVATE_KEY", "")
    ALIPAY_PUBLIC_KEY = os.getenv("ALIPAY_PUBLIC_KEY", "")
    ALIPAY_NOTIFY_URL = os.getenv(
        "ALIPAY_NOTIFY_URL", "https://your-domain.com/api/payment/alipay/notify"
    )

    ALLOWED_ORIGINS = os.getenv(
        "ALLOWED_ORIGINS", "*"
    ).split(",")


settings = Settings()