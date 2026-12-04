function P(e){return{cash:"现金",wechat:"微信支付",alipay:"支付宝",card:"银行卡"}[e]||e||"未知"}function a(e){return(Number(e)||0).toFixed(2)}function R(e){const{shopName:i="便利店",shopAddress:d="",shopPhone:p="",receiptHeader:c="",receiptFooter:x="谢谢惠顾，欢迎再次光临！",paperWidth:o="80",showBarcode:w=!0,showCashier:b=!0,orderNo:f="",cashier:$="收银员",items:y=[],subtotal:z=0,discountAmount:l=0,taxAmount:m=0,totalAmount:g=0,paymentMethod:s="wechat",receivedAmount:S=0,changeAmount:A=0,saleTime:T=new Date().toLocaleString("zh-CN")}=e,D=o==="58"?"receipt-58":"receipt-80",N=o==="58"?"20mm":"30mm",h=o==="58"?"14mm":"20mm",C=o==="58"?"14mm":"22mm",k=y.map(t=>{const F=String(t.name||"").substring(0,o==="58"?12:16),v=t.quantity||0,u=a(t.unit_price||t.price||0),H=a(t.total_price||t.subtotal||v*u),M=w&&t.barcode?`<div class="item-barcode">${t.barcode}</div>`:"";return`
      <div class="item-row">
        <div class="item-name-cell">${F}${M}</div>
        <div class="item-qty-cell">x${v}</div>
        <div class="item-price-cell">${u}</div>
        <div class="item-total-cell">${H}</div>
      </div>
    `}).join(""),n="--------------------------------",r="================================",_=s==="cash"?`
        <div class="amount-line">
          <span>收款:</span>
          <span>¥${a(S)}</span>
        </div>
        <div class="amount-line">
          <span>找零:</span>
          <span>¥${a(A)}</span>
        </div>
      `:`
        <div class="amount-line">
          <span>支付方式:</span>
          <span>${P(s)}</span>
        </div>
      `,q=`
    <div class="total-box">
      <div class="amount-line">
        <span>小计</span>
        <span>¥${a(z)}</span>
      </div>
      ${l>0?`
        <div class="amount-line">
          <span>优惠</span>
          <span>-¥${a(l)}</span>
        </div>
      `:""}
      ${m>0?`
        <div class="amount-line">
          <span>税费</span>
          <span>¥${a(m)}</span>
        </div>
      `:""}
      <div class="total-line">
        <span>合计</span>
        <span>¥${a(g)}</span>
      </div>
    </div>
  `;return`
    <div class="receipt-wrapper ${D}">
      ${c?`<div class="receipt-header">${c}</div>`:""}
      <div class="shop-name">${i}</div>
      ${d?`<div class="shop-info">地址: ${d}</div>`:""}
      ${p?`<div class="shop-info">电话: ${p}</div>`:""}
      ${r}
      <div class="order-info">
        <div>订单号: ${f}</div>
        <div>时间: ${T}</div>
        ${b?`<div>收银员: ${$}</div>`:""}
      </div>
      ${r}
      <div class="table-header">
        <div style="width:${N}">商品</div>
        <div style="width:${h};text-align:center">数量</div>
        <div style="width:${h};text-align:right">单价</div>
        <div style="width:${C};text-align:right">小计</div>
      </div>
      ${n}
      ${k}
      ${n}
      ${q}
      ${n}
      ${_}
      ${r}
      <div class="receipt-footer">${x}</div>
      <div class="thank-you">欢迎再次光临</div>
      <div class="cut-line"></div>
    </div>
  `}function L(e){const i=window.open("","_blank","width=400,height=600");if(!i){alert("无法打开打印窗口，请检查浏览器弹窗设置");return}i.document.write(`<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>打印小票</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: 'Courier New', 'SimSun', monospace;
      font-size: 12px;
      color: #000;
      background: #fff;
    }
    .receipt-wrapper {
      padding: 8px;
      word-wrap: break-word;
      word-break: break-all;
    }
    .receipt-58 { width: 58mm; }
    .receipt-80 { width: 80mm; }

    .shop-name {
      text-align: center;
      font-weight: bold;
      font-size: 16px;
      margin-bottom: 4px;
    }
    .shop-info {
      text-align: center;
      font-size: 11px;
      margin-bottom: 2px;
    }
    .receipt-header {
      text-align: center;
      font-size: 11px;
      margin-bottom: 4px;
    }
    .receipt-footer {
      text-align: center;
      font-size: 11px;
      margin-top: 4px;
    }
    .thank-you {
      text-align: center;
      font-size: 12px;
      margin-top: 4px;
      margin-bottom: 4px;
    }
    .order-info {
      font-size: 11px;
      line-height: 1.6;
      margin: 6px 0;
    }
    .table-header {
      display: flex;
      font-size: 11px;
      font-weight: bold;
      margin: 4px 0;
    }
    .item-row {
      display: flex;
      font-size: 11px;
      line-height: 1.5;
      margin-bottom: 2px;
    }
    .item-name-cell {
      flex: 1;
      min-width: 0;
    }
    .item-barcode {
      font-size: 9px;
      color: #333;
    }
    .item-qty-cell {
      text-align: center;
    }
    .item-price-cell {
      text-align: right;
    }
    .item-total-cell {
      text-align: right;
    }
    .total-box {
      margin: 6px 0;
      padding: 6px 0;
    }
    .amount-line {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      line-height: 1.8;
    }
    .total-line {
      display: flex;
      justify-content: space-between;
      font-size: 14px;
      font-weight: bold;
      border-top: 1px dashed #000;
      padding-top: 4px;
      margin-top: 2px;
    }
    .cut-line {
      border-top: 2px dashed #000;
      margin-top: 8px;
    }
    hr.divider { border: none; border-top: 1px dashed #000; margin: 4px 0; }

    @media print {
      body { width: auto; }
      .receipt-wrapper { width: 100%; padding: 4mm; }
      .receipt-58 { max-width: 58mm; }
      .receipt-80 { max-width: 80mm; }
      @page {
        margin: 0;
        size: auto;
      }
    }
  </style>
</head>
<body>
  ${e}
  <script>
    window.onload = function() {
      setTimeout(function() {
        window.print();
      }, 200);
    };
  <\/script>
</body>
</html>`),i.document.close()}function W(e){const i=R(e);L(i)}function j(e){return{shopName:(e==null?void 0:e.shopName)||(e==null?void 0:e.receiptHeader)||"便利店",shopAddress:(e==null?void 0:e.storeAddress)||"",shopPhone:(e==null?void 0:e.storePhone)||"",receiptHeader:(e==null?void 0:e.receiptHeader)||"",receiptFooter:(e==null?void 0:e.receiptFooter)||"谢谢惠顾，欢迎再次光临！",paperWidth:String((e==null?void 0:e.paperWidth)||"80"),showBarcode:(e==null?void 0:e.showBarcode)??!0,showCashier:(e==null?void 0:e.showCashier)??!0,orderNo:"TEST"+new Date().getFullYear()+String(new Date().getMonth()+1).padStart(2,"0")+String(new Date().getDate()).padStart(2,"0")+String(Date.now()).slice(-4),cashier:"收银员",items:[{name:"可口可乐 330ml",barcode:"6901668001016",quantity:2,unit_price:3.5,total_price:7},{name:"薯片 大包装",barcode:"6901668001023",quantity:1,unit_price:12.8,total_price:12.8}],subtotal:19.8,discountAmount:0,taxAmount:0,totalAmount:19.8,paymentMethod:"wechat",receivedAmount:19.8,changeAmount:0,saleTime:new Date().toLocaleString("zh-CN")}}export{j as b,W as p};
