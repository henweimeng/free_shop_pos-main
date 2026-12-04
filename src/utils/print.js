export function getPaymentText(method) {
  const map = {
    cash: '现金',
    wechat: '微信支付',
    alipay: '支付宝',
    card: '银行卡'
  }
  return map[method] || method || '未知'
}

export function formatMoney(val) {
  const n = Number(val) || 0
  return n.toFixed(2)
}

export function buildReceiptHTML(options) {
  const {
    shopName = '便利店',
    shopAddress = '',
    shopPhone = '',
    receiptHeader = '',
    receiptFooter = '谢谢惠顾，欢迎再次光临！',
    paperWidth = '80',
    showBarcode = true,
    showCashier = true,
    orderNo = '',
    cashier = '收银员',
    items = [],
    subtotal = 0,
    discountAmount = 0,
    taxAmount = 0,
    totalAmount = 0,
    paymentMethod = 'wechat',
    receivedAmount = 0,
    changeAmount = 0,
    saleTime = new Date().toLocaleString('zh-CN')
  } = options

  const widthClass = paperWidth === '58' ? 'receipt-58' : 'receipt-80'
  const col1 = paperWidth === '58' ? '20mm' : '30mm'
  const col2 = paperWidth === '58' ? '14mm' : '20mm'
  const col3 = paperWidth === '58' ? '14mm' : '22mm'

  const itemRows = items.map(item => {
    const name = String(item.name || '').substring(0, paperWidth === '58' ? 12 : 16)
    const qty = item.quantity || 0
    const price = formatMoney(item.unit_price || item.price || 0)
    const lineTotal = formatMoney(item.total_price || item.subtotal || (qty * price))
    const bc = showBarcode && item.barcode ? `<div class="item-barcode">${item.barcode}</div>` : ''
    return `
      <div class="item-row">
        <div class="item-name-cell">${name}${bc}</div>
        <div class="item-qty-cell">x${qty}</div>
        <div class="item-price-cell">${price}</div>
        <div class="item-total-cell">${lineTotal}</div>
      </div>
    `
  }).join('')

  const divider = '--------------------------------'
  const thickDivider = '================================'

  const paymentSection = paymentMethod === 'cash'
    ? `
        <div class="amount-line">
          <span>收款:</span>
          <span>¥${formatMoney(receivedAmount)}</span>
        </div>
        <div class="amount-line">
          <span>找零:</span>
          <span>¥${formatMoney(changeAmount)}</span>
        </div>
      `
    : `
        <div class="amount-line">
          <span>支付方式:</span>
          <span>${getPaymentText(paymentMethod)}</span>
        </div>
      `

  const totalSection = `
    <div class="total-box">
      <div class="amount-line">
        <span>小计</span>
        <span>¥${formatMoney(subtotal)}</span>
      </div>
      ${discountAmount > 0 ? `
        <div class="amount-line">
          <span>优惠</span>
          <span>-¥${formatMoney(discountAmount)}</span>
        </div>
      ` : ''}
      ${taxAmount > 0 ? `
        <div class="amount-line">
          <span>税费</span>
          <span>¥${formatMoney(taxAmount)}</span>
        </div>
      ` : ''}
      <div class="total-line">
        <span>合计</span>
        <span>¥${formatMoney(totalAmount)}</span>
      </div>
    </div>
  `

  return `
    <div class="receipt-wrapper ${widthClass}">
      ${receiptHeader ? `<div class="receipt-header">${receiptHeader}</div>` : ''}
      <div class="shop-name">${shopName}</div>
      ${shopAddress ? `<div class="shop-info">地址: ${shopAddress}</div>` : ''}
      ${shopPhone ? `<div class="shop-info">电话: ${shopPhone}</div>` : ''}
      ${thickDivider}
      <div class="order-info">
        <div>订单号: ${orderNo}</div>
        <div>时间: ${saleTime}</div>
        ${showCashier ? `<div>收银员: ${cashier}</div>` : ''}
      </div>
      ${thickDivider}
      <div class="table-header">
        <div style="width:${col1}">商品</div>
        <div style="width:${col2};text-align:center">数量</div>
        <div style="width:${col2};text-align:right">单价</div>
        <div style="width:${col3};text-align:right">小计</div>
      </div>
      ${divider}
      ${itemRows}
      ${divider}
      ${totalSection}
      ${divider}
      ${paymentSection}
      ${thickDivider}
      <div class="receipt-footer">${receiptFooter}</div>
      <div class="thank-you">欢迎再次光临</div>
      <div class="cut-line"></div>
    </div>
  `
}

export function openReceiptPrintHTML(html) {
  const printWindow = window.open('', '_blank', 'width=400,height=600')
  if (!printWindow) {
    alert('无法打开打印窗口，请检查浏览器弹窗设置')
    return
  }

  printWindow.document.write(`<!DOCTYPE html>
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
  ${html}
  <script>
    window.onload = function() {
      setTimeout(function() {
        window.print();
      }, 200);
    };
  </script>
</body>
</html>`)

  printWindow.document.close()
}

export function printReceipt(options) {
  const html = buildReceiptHTML(options)
  openReceiptPrintHTML(html)
}

export function buildDemoReceiptOptions(settings) {
  return {
    shopName: settings?.shopName || settings?.receiptHeader || '便利店',
    shopAddress: settings?.storeAddress || '',
    shopPhone: settings?.storePhone || '',
    receiptHeader: settings?.receiptHeader || '',
    receiptFooter: settings?.receiptFooter || '谢谢惠顾，欢迎再次光临！',
    paperWidth: String(settings?.paperWidth || '80'),
    showBarcode: settings?.showBarcode ?? true,
    showCashier: settings?.showCashier ?? true,
    orderNo: 'TEST' + new Date().getFullYear() + String(new Date().getMonth() + 1).padStart(2, '0') + String(new Date().getDate()).padStart(2, '0') + String(Date.now()).slice(-4),
    cashier: '收银员',
    items: [
      { name: '可口可乐 330ml', barcode: '6901668001016', quantity: 2, unit_price: 3.50, total_price: 7.00 },
      { name: '薯片 大包装', barcode: '6901668001023', quantity: 1, unit_price: 12.80, total_price: 12.80 }
    ],
    subtotal: 19.80,
    discountAmount: 0,
    taxAmount: 0,
    totalAmount: 19.80,
    paymentMethod: 'wechat',
    receivedAmount: 19.80,
    changeAmount: 0,
    saleTime: new Date().toLocaleString('zh-CN')
  }
}