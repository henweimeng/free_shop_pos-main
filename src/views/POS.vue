<template>
  <div class="pos-container">
    <!-- 左侧区域 -->
    <div class="pos-left">
      <!-- 搜索栏 -->
      <div class="search-section card">
        <el-input
          v-model="searchKeyword"
          placeholder="扫描条码或输入商品名称"
          size="large"
          clearable
          @keyup.enter="handleSearch"
          @clear="searchKeyword = ''"
        >
          <template #prepend>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleSearch">搜索</el-button>
          </template>
        </el-input>
      </div>

      <!-- 商品分类 -->
      <div class="category-section card">
        <div class="card-header">
          <span class="card-title">商品分类</span>
        </div>
        <div class="category-tabs">
          <el-button
            :type="selectedCategory === '' ? 'primary' : 'default'"
            size="small"
            @click="setCategory('')"
          >
            全部
          </el-button>
          <el-button
            v-for="category in productsStore.categories"
            :key="category.id"
            :type="selectedCategory === category.name ? 'primary' : 'default'"
            size="small"
            @click="setCategory(category.name)"
          >
            {{ category.name }}
          </el-button>
        </div>
      </div>

      <!-- 商品列表 -->
      <div class="products-section card">
        <div class="card-header">
          <span class="card-title">商品列表</span>
          <span class="product-count">共 {{ filteredProducts.length }} 件商品</span>
        </div>
        <div class="product-grid">
          <div
            v-for="product in filteredProducts"
            :key="product.id"
            class="product-item"
            @click="addToCart(product)"
          >
            <div class="product-image">
              <el-icon size="40"><Box /></el-icon>
            </div>
            <div class="product-info">
              <div class="product-name">{{ product.name }}</div>
              <div class="product-price">¥{{ product.price.toFixed(2) }}</div>
              <div class="product-stock">库存: {{ product.stock }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧购物车 -->
    <div class="pos-right">
      <!-- 购物车 -->
      <div class="cart-container">
        <div class="cart-header">
          <span>购物车 ({{ cartStore.itemCount }})</span>
          <el-button
            v-if="cartStore.items.length > 0"
            type="danger"
            size="small"
            @click="clearCart"
          >
            清空
          </el-button>
        </div>

        <div class="cart-items">
          <div
            v-for="item in cartStore.items"
            :key="item.product_id"
            class="cart-item"
          >
            <div class="item-info">
              <div class="item-name">{{ item.name }}</div>
              <div class="item-price">¥{{ item.unit_price.toFixed(2) }}</div>
            </div>
            <div class="item-controls">
              <el-input-number
                v-model="item.quantity"
                :min="1"
                :max="getProductStock(item.product_id)"
                size="small"
                @change="updateQuantity(item.product_id, $event)"
              />
            </div>
            <div class="item-total">
              ¥{{ item.total_price.toFixed(2) }}
            </div>
            <div class="item-actions">
              <el-button
                type="danger"
                size="small"
                circle
                @click="removeFromCart(item.product_id)"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
        </div>



        <!-- 优惠设置 - 隐藏 -->
        <!-- <div class="discount-section">
          <el-row :gutter="10">
            <el-col :span="12">
              <el-input
                v-model.number="customDiscount"
                placeholder="折扣%"
                type="number"
                :min="0"
                :max="100"
                @change="setDiscount"
              >
                <template #append>%</template>
              </el-input>
            </el-col>
            <el-col :span="12">
              <el-select v-model="cartStore.paymentMethod" placeholder="支付方式">
                <el-option label="现金" value="cash" />
                <el-option label="微信" value="wechat" />
                <el-option label="支付宝" value="alipay" />
                <el-option label="银行卡" value="card" />
              </el-select>
            </el-col>
          </el-row>
        </div> -->

        <!-- 金额汇总 -->
        <div class="amount-summary">
          <div class="amount-row">
            <span>小计:</span>
            <span>¥{{ cartStore.subtotal.toFixed(2) }}</span>
          </div>
          <div class="amount-row" v-if="cartStore.discountAmount > 0">
            <span>优惠:</span>
            <span class="discount">-¥{{ cartStore.discountAmount.toFixed(2) }}</span>
          </div>
          <div class="amount-row total">
            <span>合计:</span>
            <span>¥{{ cartStore.totalAmount.toFixed(2) }}</span>
          </div>
        </div>

        <!-- 支付方式选择 -->
        <div class="payment-methods">
          <div class="section-label">选择支付方式</div>
          <div class="method-buttons">
            <div
              class="method-btn cash"
              :class="{ active: cartStore.paymentMethod === 'cash' }"
              @click="selectPaymentMethod('cash')"
            >
              <el-icon :size="28"><Money /></el-icon>
              <span>现金</span>
            </div>
            <div
              class="method-btn wechat"
              :class="{ active: cartStore.paymentMethod === 'wechat' }"
              @click="selectPaymentMethod('wechat')"
            >
              <el-icon :size="28"><ChatDotRound /></el-icon>
              <span>微信</span>
            </div>
            <div
              class="method-btn alipay"
              :class="{ active: cartStore.paymentMethod === 'alipay' }"
              @click="selectPaymentMethod('alipay')"
            >
              <el-icon :size="28"><Wallet /></el-icon>
              <span>支付宝</span>
            </div>
            <div
              class="method-btn card"
              :class="{ active: cartStore.paymentMethod === 'card' }"
              @click="selectPaymentMethod('card')"
            >
              <el-icon :size="28"><CreditCard /></el-icon>
              <span>银行卡</span>
            </div>
          </div>
        </div>

        <!-- 现金收款（仅现金支付时显示） -->
        <div v-if="cartStore.paymentMethod === 'cash'" class="cash-payment">
          <div class="section-label">
            <span>应收: <strong class="amount-text">¥{{ cartStore.totalAmount.toFixed(2) }}</strong></span>
          </div>
          <el-input
            v-model.number="cashReceivedAmount"
            placeholder="请输入收款金额"
            size="large"
            type="number"
            @input="onCashAmountChange"
          >
            <template #prepend>收款</template>
            <template #append>元</template>
          </el-input>
          <div class="quick-amounts">
            <el-button
              v-for="amt in quickCashAmounts"
              :key="amt"
              size="small"
              @click="setCashAmount(amt)"
            >
              ¥{{ amt }}
            </el-button>
            <el-button
              size="small"
              type="primary"
              plain
              @click="setCashAmount(cartStore.totalAmount)"
            >
              正好
            </el-button>
          </div>
          <div class="cash-result" v-if="cashChangeAmount >= 0 && cashReceivedAmount > 0">
            <span>找零: <strong class="change-text">¥{{ cashChangeAmount.toFixed(2) }}</strong></span>
          </div>
          <div class="cash-error" v-else-if="cashReceivedAmount > 0 && cashReceivedAmount < cartStore.totalAmount">
            收款不足，还差 ¥{{ (cartStore.totalAmount - cashReceivedAmount).toFixed(2) }}
          </div>
        </div>

        <!-- 非现金支付提示 -->
        <div v-else class="online-payment-hint">
          <div class="hint-content">
            <el-icon :size="20" :color="paymentIconColor"><component :is="paymentIcon" /></el-icon>
            <span>{{ paymentLabel }}</span>
          </div>
          <div class="hint-amount">
            应付金额 <strong>¥{{ cartStore.totalAmount.toFixed(2) }}</strong>
          </div>
        </div>

        <!-- 结账按钮 -->
        <div class="checkout-section">
          <el-button
            type="primary"
            size="large"
            :disabled="!canCheckout || !isPaymentValid"
            @click="handleCheckout"
            :loading="isCheckingOut"
            style="width: 100%; height: 48px; font-size: 16px;"
          >
            确认收款 (¥{{ cartStore.totalAmount.toFixed(2) }})
          </el-button>
          <div class="checkout-count">{{ cartStore.itemCount }} 件商品</div>
        </div>
      </div>
    </div>

    <!-- 微信/支付宝扫码支付对话框 -->
    <el-dialog
      v-model="showQRDialog"
      :title="qrPaymentTitle"
      width="400px"
      center
      :close-on-click-modal="false"
      :show-close="true"
    >
      <div class="qr-payment-content">
        <div class="qr-amount-section">
          <div class="qr-amount-label">应付金额</div>
          <div class="qr-amount">¥{{ cartStore.totalAmount.toFixed(2) }}</div>
        </div>

        <div v-if="qrIsPaid" class="qr-paid-success">
          <el-icon :size="48" color="#67c23a"><CircleCheckFilled /></el-icon>
          <div class="paid-text">付款成功</div>
        </div>
        
        <div v-else class="qr-code-wrapper">
          <img v-if="qrCodeDataUrl && !qrIsLoading" :src="qrCodeDataUrl" class="qr-code-img" alt="收款二维码" />
          <div v-else class="qr-code-loading">
            <el-icon v-if="qrIsLoading" class="is-loading" :size="32"><Loading /></el-icon>
            <span>{{ qrIsLoading ? '向支付网关下单中...' : '等待生成二维码' }}</span>
          </div>
        </div>

        <div v-if="qrOrderNo" class="qr-order-info">
          <span>订单号: {{ qrOrderNo }}</span>
        </div>

        <div v-if="!qrIsPaid" class="qr-timer">
          <el-icon :size="14"><Clock /></el-icon>
          <span>二维码有效期 {{ Math.floor(qrRemainingSeconds / 60) }}分{{ qrRemainingSeconds % 60 }}秒</span>
        </div>

        <div v-if="!qrIsPaid" class="qr-tip">
          请顾客使用 <strong>{{ qrPaymentTitle }}</strong> 扫描上方二维码完成付款
          <div class="qr-poll-hint">自动轮询支付结果中...</div>
        </div>

        <div class="qr-actions">
          <el-button
            v-if="!qrIsPaid"
            size="large"
            @click="handleQRCancel"
          >
            取消支付
          </el-button>
          <el-button
            v-if="!qrIsPaid"
            size="large"
            type="warning"
            plain
            @click="handleQRConfirm"
          >
            手动确认收款
          </el-button>
          <el-button
            v-if="qrIsPaid"
            type="success"
            size="large"
            @click="stopQRTimer(); stopPayPolling(); showQRDialog = false; doCheckout()"
            style="width:100%"
          >
            ✅ 完成结账
          </el-button>
        </div>

        <div v-if="!qrIsPaid && qrRemainingSeconds <= 60 && qrRemainingSeconds > 0" class="qr-refresh">
          <el-button link type="primary" size="small" @click="refreshQRCode">
            刷新二维码
          </el-button>
        </div>
      </div>
    </el-dialog>

    <!-- 结账成功对话框 -->
    <el-dialog
      v-model="showReceiptDialog"
      title="结账成功"
      width="400px"
      center
      :close-on-click-modal="false"
    >
      <div class="receipt-content">
        <h3>{{ appStore.settings.shopName }}</h3>
        <p>订单号: {{ lastOrderNo }}</p>
        <p>时间: {{ new Date().toLocaleString() }}</p>
        <hr>
        <div v-for="item in lastOrderItems" :key="item.product_id" class="receipt-item">
          <span>{{ item.name }}</span>
          <span>{{ item.quantity }}x{{ item.unit_price.toFixed(2) }}</span>
          <span>¥{{ item.total_price.toFixed(2) }}</span>
        </div>
        <hr>
        <div class="receipt-total">
          <p>小计: ¥{{ lastOrderSubtotal.toFixed(2) }}</p>
          <p v-if="lastOrderDiscount > 0">优惠: -¥{{ lastOrderDiscount.toFixed(2) }}</p>
          <p><strong>合计: ¥{{ lastOrderTotal.toFixed(2) }}</strong></p>
          <p v-if="lastPaymentMethod === 'cash'">收款: ¥{{ lastReceivedAmount.toFixed(2) }}</p>
          <p v-if="lastPaymentMethod === 'cash'">找零: ¥{{ lastChangeAmount.toFixed(2) }}</p>
        </div>
        <hr>
        <p class="receipt-footer">{{ appStore.settings.receiptFooter }}</p>
      </div>
      <template #footer>
        <el-button @click="printReceipt">打印小票</el-button>
        <el-button type="primary" @click="showReceiptDialog = false">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onBeforeUnmount } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Money, ChatDotRound, Wallet, CreditCard, Loading, Clock, CircleCheckFilled } from '@element-plus/icons-vue'
import QRCode from 'qrcode'
import { useProductsStore } from '../stores/products'
import { useCartStore } from '../stores/cart'
import { useAppStore } from '../stores/app'
import { printReceipt as printUtil } from '../utils/print.js'

const productsStore = useProductsStore()
const cartStore = useCartStore()
const appStore = useAppStore()

const searchKeyword = ref('')
const selectedCategory = ref('')
const customDiscount = ref(0)
const showReceiptDialog = ref(false)
const lastOrderNo = ref('')
const lastOrderItems = ref([])
const lastOrderSubtotal = ref(0)
const lastOrderDiscount = ref(0)
const lastOrderTotal = ref(0)
const lastPaymentMethod = ref('')
const lastReceivedAmount = ref(0)
const lastChangeAmount = ref(0)
const lastSaleTime = ref('')
const isCheckingOut = ref(false)

const cashReceivedAmount = ref(0)
const quickCashAmounts = [50, 100, 200, 500]

const showQRDialog = ref(false)
const qrCodeDataUrl = ref('')
const qrRemainingSeconds = ref(600)
const qrIsLoading = ref(false)
const qrIsPaid = ref(false)
const qrOrderNo = ref('')
let qrTimer = null
let payPollTimer = null
const PAYMENT_BACKEND_URL = appStore.settings.paymentBackendUrl || 'http://localhost:8001'

const formatMoney = (val) => Number(val || 0).toFixed(2)

const requestPaymentBackend = async (path, options = {}) => {
  const url = `${PAYMENT_BACKEND_URL}${path}`
  const resp = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  })
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}))
    throw new Error(err.detail || `请求后端失败 (HTTP ${resp.status})`)
  }
  return resp.json()
}

if (!cartStore.paymentMethod) {
  cartStore.setPaymentMethod('cash')
}
cartStore.setDiscount(0)

const paymentConfigMap = {
  cash: { label: '现金支付', icon: Money, color: '#67c23a' },
  wechat: { label: '微信支付', icon: ChatDotRound, color: '#07c160' },
  alipay: { label: '支付宝', icon: Wallet, color: '#1677ff' },
  card: { label: '银行卡支付', icon: CreditCard, color: '#909399' }
}

const paymentLabel = computed(() => paymentConfigMap[cartStore.paymentMethod]?.label || '')
const paymentIcon = computed(() => paymentConfigMap[cartStore.paymentMethod]?.icon || Money)
const paymentIconColor = computed(() => paymentConfigMap[cartStore.paymentMethod]?.color || '#606266')

const qrPaymentTitle = computed(() => {
  return cartStore.paymentMethod === 'wechat' ? '微信支付' : '支付宝支付'
})

const cashChangeAmount = computed(() => {
  return Math.max(0, (cashReceivedAmount.value || 0) - cartStore.totalAmount)
})

const isPaymentValid = computed(() => {
  if (cartStore.paymentMethod === 'cash') {
    return cashReceivedAmount.value >= cartStore.totalAmount && cashReceivedAmount.value > 0
  }
  return true
})

const filteredProducts = computed(() => {
  let products = productsStore.products.filter(p => p.is_active && p.stock > 0)
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    products = products.filter(p =>
      p.name.toLowerCase().includes(keyword) ||
      p.barcode?.includes(keyword)
    )
  }
  if (selectedCategory.value) {
    const categoryObj = productsStore.categories.find(cat => cat.name === selectedCategory.value)
    if (categoryObj) {
      products = products.filter(p => p.category_id === categoryObj.id)
    }
  }
  return products
})

const canCheckout = computed(() => cartStore.items.length > 0)

watch(searchKeyword, (newVal) => {
  productsStore.setSearchKeyword(newVal)
})

watch(() => cartStore.totalAmount, () => {
  if (cartStore.paymentMethod === 'cash' && cashReceivedAmount.value === 0) {
    cashReceivedAmount.value = 0
  }
})

const selectPaymentMethod = (method) => {
  if (cartStore.paymentMethod === method) return
  cartStore.setPaymentMethod(method)
  if (method !== 'cash') {
    cartStore.setReceivedAmount(cartStore.totalAmount)
  }
  if (showQRDialog.value) {
    stopQRTimer()
    showQRDialog.value = false
  }
}

const onCashAmountChange = () => {
  cartStore.setReceivedAmount(cashReceivedAmount.value || 0)
}

const setCashAmount = (amt) => {
  cashReceivedAmount.value = Number(amt.toFixed(2))
  cartStore.setReceivedAmount(cashReceivedAmount.value)
}

const stopQRTimer = () => {
  if (qrTimer) {
    clearInterval(qrTimer)
    qrTimer = null
  }
}

const stopPayPolling = () => {
  if (payPollTimer) {
    clearInterval(payPollTimer)
    payPollTimer = null
  }
}

const startQRTimer = () => {
  stopQRTimer()
  qrRemainingSeconds.value = 600
  qrTimer = setInterval(() => {
    qrRemainingSeconds.value--
    if (qrRemainingSeconds.value <= 0) {
      stopQRTimer()
      stopPayPolling()
      ElMessage.warning('二维码已过期，请刷新')
    }
  }, 1000)
}

const startPayPolling = (orderNo) => {
  stopPayPolling()
  payPollTimer = setInterval(async () => {
    try {
      const data = await requestPaymentBackend(`/api/payment/query/${orderNo}`)
      if (data.paid) {
        stopPayPolling()
        stopQRTimer()
        qrIsPaid.value = true
        ElMessage.success('✅ 收到付款！')
        setTimeout(async () => {
          showQRDialog.value = false
          await doCheckout()
        }, 600)
      }
    } catch (e) {
      console.warn('查单轮询异常:', e.message)
    }
  }, 2000)
}

const generateQRCode = async () => {
  const payType = cartStore.paymentMethod
  const amount = Number(cartStore.totalAmount || 0)
  const shopName = appStore.settings.shopName || '便利店'
  const description = `${shopName} - ${cartStore.itemCount || 0}件商品`

  qrIsLoading.value = true
  qrIsPaid.value = false

  try {
    const data = await requestPaymentBackend('/api/payment/create', {
      method: 'POST',
      body: JSON.stringify({
        pay_type: payType,
        amount,
        description
      })
    })

    qrOrderNo.value = data.order_no
    qrRemainingSeconds.value = data.expire_seconds || 600

    qrCodeDataUrl.value = await QRCode.toDataURL(data.qr_code_url, {
      width: 220,
      margin: 2,
      color: { dark: '#000000', light: '#ffffff' }
    })

    startQRTimer()
    startPayPolling(data.order_no)
  } catch (err) {
    console.error('下单失败:', err)
    ElMessage.error(`下单失败: ${err.message}`)
    throw err
  } finally {
    qrIsLoading.value = false
  }
}

const refreshQRCode = async () => {
  try {
    await generateQRCode()
    ElMessage.success('二维码已刷新')
  } catch {
  }
}

const openQRDialog = async () => {
  try {
    showQRDialog.value = true
    await generateQRCode()
  } catch {
    showQRDialog.value = false
  }
}

const handleQRCancel = () => {
  stopQRTimer()
  stopPayPolling()
  showQRDialog.value = false
  qrCodeDataUrl.value = ''
  qrIsPaid.value = false
  qrOrderNo.value = ''
}

const handleQRConfirm = async () => {
  try {
    await ElMessageBox.confirm(
      '确认顾客已完成付款？',
      '收款确认',
      {
        confirmButtonText: '已付款，完成结账',
        cancelButtonText: '还没收到',
        type: 'success'
      }
    )
    stopQRTimer()
    stopPayPolling()
    showQRDialog.value = false
    await doCheckout()
  } catch {
  }
}

const setCategory = (category) => {
  selectedCategory.value = category
  productsStore.setSelectedCategory(category)
}

const handleSearch = async () => {
  if (!searchKeyword.value.trim()) return
  if (/^\d{8,}$/.test(searchKeyword.value)) {
    try {
      await cartStore.addProductByBarcode(searchKeyword.value)
      searchKeyword.value = ''
      ElMessage.success('商品已添加到购物车')
    } catch (error) {
      ElMessage.error(error.message)
    }
  }
}

const addToCart = (product) => {
  try {
    cartStore.addItem(product, 1)
    ElMessage.success(`${product.name} 已添加到购物车`)
  } catch (error) {
    ElMessage.error(error.message)
  }
}

const removeFromCart = (productId) => {
  cartStore.removeItem(productId)
}

const updateQuantity = (productId, quantity) => {
  cartStore.updateItemQuantity(productId, quantity)
}

const clearCart = async () => {
  try {
    await ElMessageBox.confirm('确定要清空购物车吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    cartStore.clearCart()
    cashReceivedAmount.value = 0
    ElMessage.success('购物车已清空')
  } catch {
  }
}

const getProductStock = (productId) => {
  const product = productsStore.getProductById(productId)
  return product?.stock || 0
}

const setDiscount = () => {
  cartStore.setDiscount(customDiscount.value || 0)
}

const handleCheckout = async () => {
  if (cartStore.paymentMethod === 'wechat' || cartStore.paymentMethod === 'alipay') {
    openQRDialog()
    return
  }
  await doCheckout()
}

const doCheckout = async () => {
  try {
    isCheckingOut.value = true
    if (cartStore.paymentMethod !== 'cash') {
      cartStore.setReceivedAmount(cartStore.totalAmount)
    } else {
      cartStore.setReceivedAmount(cashReceivedAmount.value)
    }

    const now = new Date()
    lastSaleTime.value = now.toLocaleString('zh-CN')

    const result = await cartStore.checkout()

    lastOrderNo.value = result.orderNo
    lastOrderItems.value = result.items
    lastOrderSubtotal.value = result.subtotal
    lastOrderDiscount.value = result.discountAmount
    lastOrderTotal.value = result.totalAmount
    lastPaymentMethod.value = result.paymentMethod
    lastReceivedAmount.value = result.receivedAmount
    lastChangeAmount.value = result.changeAmount

    showReceiptDialog.value = true
    cashReceivedAmount.value = 0
    customDiscount.value = 0

    if (appStore.settings.autoPrint) {
      setTimeout(() => {
        doPrintReceipt()
      }, 300)
    }

    ElMessage.success('结账成功！')
  } catch (error) {
    ElMessage.error(error.message)
  } finally {
    isCheckingOut.value = false
  }
}

const doPrintReceipt = () => {
  printUtil({
    shopName: appStore.settings.shopName || '便利店',
    shopAddress: appStore.settings.storeAddress || '',
    shopPhone: appStore.settings.storePhone || '',
    receiptHeader: appStore.settings.receiptHeader || '',
    receiptFooter: appStore.settings.receiptFooter || '谢谢惠顾，欢迎再次光临！',
    paperWidth: String(appStore.settings.paperWidth || '80'),
    showBarcode: appStore.settings.showBarcode !== false,
    showCashier: appStore.settings.showCashier !== false,
    orderNo: lastOrderNo.value,
    cashier: appStore.currentUser?.name || '收银员',
    items: lastOrderItems.value.map(item => ({
      name: item.name,
      barcode: item.barcode,
      quantity: item.quantity,
      unit_price: item.unit_price,
      total_price: item.total_price
    })),
    subtotal: lastOrderSubtotal.value,
    discountAmount: lastOrderDiscount.value,
    taxAmount: 0,
    totalAmount: lastOrderTotal.value,
    paymentMethod: lastPaymentMethod.value,
    receivedAmount: lastReceivedAmount.value,
    changeAmount: lastChangeAmount.value,
    saleTime: lastSaleTime.value
  })
}

const printReceipt = () => {
  doPrintReceipt()
}

onBeforeUnmount(() => {
  stopQRTimer()
  stopPayPolling()
})
</script>

<style scoped>
.pos-container {
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 20px;
  height: calc(100vh - 100px);
  padding: 20px;
}

.pos-left {
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
}

.pos-right {
  display: flex;
  flex-direction: column;
}

.card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.product-count {
  font-size: 14px;
  color: #666;
}

.category-tabs {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.products-section {
  flex: 1;
  overflow: hidden;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 15px;
  max-height: 400px;
  overflow-y: auto;
}

.product-item {
  border: 1px solid #e6e6e6;
  border-radius: 8px;
  padding: 15px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  background: white;
}

.product-item:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
  transform: translateY(-2px);
}

.product-image {
  margin-bottom: 10px;
  color: #409eff;
}

.product-name {
  font-size: 14px;
  color: #333;
  margin-bottom: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-price {
  font-size: 16px;
  font-weight: 600;
  color: #e74c3c;
  margin-bottom: 5px;
}

.product-stock {
  font-size: 12px;
  color: #666;
}

.cart-container {
  background: white;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  height: 100%;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.cart-header {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
}

.cart-items {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
  max-height: 300px;
}

.cart-item {
  display: grid;
  grid-template-columns: 1fr auto auto auto;
  gap: 10px;
  align-items: center;
  padding: 10px;
  border-bottom: 1px solid #f5f5f5;
}

.cart-item:last-child {
  border-bottom: none;
}

.item-info {
  min-width: 0;
}

.item-name {
  font-size: 14px;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-price {
  font-size: 12px;
  color: #666;
}

.item-total {
  font-size: 14px;
  font-weight: 600;
  color: #e74c3c;
  text-align: right;
}

.discount-section {
  padding: 15px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.amount-summary {
  padding: 15px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.amount-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
}

.amount-row.total {
  font-size: 18px;
  font-weight: 600;
  color: #e74c3c;
  border-top: 1px solid #f0f0f0;
  padding-top: 8px;
  margin-top: 8px;
}

.discount {
  color: #67c23a;
}

.payment-methods {
  padding: 15px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.section-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 10px;
}

.method-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.method-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 12px 6px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  background: #fafafa;
  gap: 6px;
}

.method-btn:hover {
  border-color: #409eff;
  background: #ecf5ff;
}

.method-btn.active {
  border-width: 2px;
  border-style: solid;
  background: #fff;
}

.method-btn.cash.active {
  border-color: #67c23a;
  background: #f0f9eb;
  color: #67c23a;
}

.method-btn.wechat.active {
  border-color: #07c160;
  background: #edfff4;
  color: #07c160;
}

.method-btn.alipay.active {
  border-color: #1677ff;
  background: #e8f4ff;
  color: #1677ff;
}

.method-btn.card.active {
  border-color: #909399;
  background: #f4f4f5;
  color: #606266;
}

.method-btn span {
  font-size: 12px;
  font-weight: 500;
}

.cash-payment {
  padding: 15px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.amount-text {
  color: #e74c3c;
  font-size: 16px;
}

.quick-amounts {
  display: flex;
  gap: 6px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.cash-result {
  margin-top: 10px;
  padding: 8px 12px;
  background: #f0f9eb;
  border-radius: 4px;
  text-align: center;
  font-size: 14px;
  color: #67c23a;
}

.change-text {
  font-size: 18px;
  color: #67c23a;
}

.cash-error {
  margin-top: 10px;
  padding: 8px 12px;
  background: #fef0f0;
  border-radius: 4px;
  text-align: center;
  font-size: 13px;
  color: #f56c6c;
}

.online-payment-hint {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  text-align: center;
}

.hint-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
}

.hint-amount {
  font-size: 13px;
  color: #909399;
}

.hint-amount strong {
  color: #e74c3c;
  font-size: 18px;
  margin-left: 4px;
}

.checkout-section {
  padding: 20px;
}

.checkout-count {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.qr-payment-content {
  padding: 10px 0;
}

.qr-amount-section {
  text-align: center;
  margin-bottom: 16px;
}

.qr-amount-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 4px;
}

.qr-amount {
  font-size: 28px;
  font-weight: 700;
  color: #e74c3c;
}

.qr-code-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 12px;
  background: #fafafa;
  border-radius: 8px;
  margin-bottom: 12px;
  border: 1px solid #ebeef5;
  min-height: 230px;
}

.qr-code-img {
  width: 220px;
  height: 220px;
}

.qr-paid-success {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px 12px;
  background: #f0f9eb;
  border-radius: 8px;
  margin-bottom: 12px;
  border: 2px solid #67c23a;
  min-height: 230px;
  gap: 12px;
}

.qr-paid-success .paid-text {
  font-size: 22px;
  font-weight: 700;
  color: #67c23a;
}

.qr-order-info {
  text-align: center;
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
  font-family: monospace;
}

.qr-poll-hint {
  margin-top: 4px;
  font-size: 11px;
  color: #c0c4cc;
}

.qr-code-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  color: #909399;
}

.qr-timer {
  text-align: center;
  font-size: 13px;
  color: #e6a23c;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.qr-tip {
  text-align: center;
  font-size: 13px;
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.5;
}

.qr-actions {
  display: flex;
  gap: 10px;
}

.qr-actions .el-button {
  flex: 1;
}

.qr-refresh {
  text-align: center;
  margin-top: 10px;
}

.receipt-content {
  text-align: center;
  font-family: monospace;
}

.receipt-content h3 {
  margin-bottom: 10px;
  color: #333;
}

.receipt-item {
  display: flex;
  justify-content: space-between;
  margin: 5px 0;
  font-size: 14px;
}

.receipt-total {
  margin: 10px 0;
}

.receipt-footer {
  margin-top: 10px;
  font-style: italic;
  color: #666;
}

@media (max-width: 1200px) {
  .pos-container {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr auto;
  }

  .cart-container {
    max-height: 400px;
  }
}
</style>