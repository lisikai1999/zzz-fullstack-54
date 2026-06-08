<template>
  <div class="packing-form">
    <h2>选择商品</h2>

    <div class="product-list">
      <div v-for="product in store.products" :key="product.id" class="product-item">
        <div class="product-info">
          <span class="product-name">{{ product.name }}</span>
          <span class="product-dims">{{ product.length }}×{{ product.width }}×{{ product.height }}mm</span>
          <span class="product-weight">{{ product.weight }}g</span>
          <span v-if="product.is_fragile" class="tag fragile">易碎</span>
          <span v-if="product.orientation_constraint === 'this_side_up'" class="tag orient">勿倒置</span>
        </div>
        <div class="quantity-control">
          <button class="qty-btn" @click="decreaseQty(product.id)">-</button>
          <span class="qty">{{ getQty(product.id) }}</span>
          <button class="qty-btn" @click="increaseQty(product.id)">+</button>
        </div>
      </div>
    </div>

    <h2>可选箱型</h2>
    <div class="box-selection">
      <label v-for="box in store.boxTypes" :key="box.id" class="box-check">
        <input type="checkbox" :value="box.id" v-model="selectedBoxIds" />
        <span>{{ box.name }} ({{ box.inner_length }}×{{ box.inner_width }}×{{ box.inner_height }}mm, ¥{{ box.cost }})</span>
      </label>
    </div>

    <h2>优化目标</h2>
    <div class="optimize-options">
      <label><input type="radio" value="utilization" v-model="optimizeFor" /> 最大利用率</label>
      <label><input type="radio" value="boxes" v-model="optimizeFor" /> 最少箱数</label>
      <label><input type="radio" value="cost" v-model="optimizeFor" /> 最低成本</label>
    </div>

    <button class="primary pack-btn" @click="handlePack" :disabled="!hasItems || store.loading">
      {{ store.loading ? '计算中...' : '开始装箱' }}
    </button>

    <div v-if="store.selectedSolution" class="palletize-section">
      <h2>托盘码垛</h2>
      <select v-model="selectedPalletId">
        <option v-for="p in store.palletSpecs" :key="p.id" :value="p.id">
          {{ p.name }} ({{ p.length }}×{{ p.width }}mm)
        </option>
      </select>
      <button class="secondary" @click="handlePalletize" :disabled="store.loading">
        码垛规划
      </button>
    </div>

    <div v-if="store.error" class="error">{{ store.error }}</div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { usePackingStore } from '../stores/packingStore'

const store = usePackingStore()
const quantities = ref({})
const selectedBoxIds = ref([])
const optimizeFor = ref('utilization')
const selectedPalletId = ref(1)

const hasItems = computed(() => Object.values(quantities.value).some(q => q > 0))

function getQty(productId) {
  return quantities.value[productId] || 0
}

function increaseQty(productId) {
  quantities.value[productId] = (quantities.value[productId] || 0) + 1
}

function decreaseQty(productId) {
  if (quantities.value[productId] > 0) {
    quantities.value[productId]--
  }
}

async function handlePack() {
  const items = Object.entries(quantities.value)
    .filter(([, qty]) => qty > 0)
    .map(([id, qty]) => ({ product_id: parseInt(id), quantity: qty }))

  await store.runPacking(items, selectedBoxIds.value, optimizeFor.value)
}

async function handlePalletize() {
  await store.runPalletization(selectedPalletId.value)
}
</script>

<style scoped>
.packing-form h2 {
  font-size: 14px;
  font-weight: 600;
  margin: 16px 0 8px;
  color: #555;
}

.packing-form h2:first-child { margin-top: 0; }

.product-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.product-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  font-size: 12px;
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.product-name { font-weight: 500; font-size: 13px; }
.product-dims, .product-weight { color: #888; font-size: 11px; }

.tag {
  display: inline-block;
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 10px;
  width: fit-content;
}

.tag.fragile { background: #fce4ec; color: #c62828; }
.tag.orient { background: #fff3e0; color: #e65100; }

.quantity-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.qty-btn {
  width: 24px;
  height: 24px;
  border-radius: 4px;
  background: #e8f0fe;
  color: #1a73e8;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.qty { font-size: 14px; min-width: 20px; text-align: center; }

.box-selection {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 12px;
}

.box-check { display: flex; align-items: center; gap: 6px; }

.optimize-options {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}

.pack-btn {
  width: 100%;
  margin-top: 16px;
  padding: 12px;
  font-size: 15px;
}

.palletize-section {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid #e0e0e0;
}

.palletize-section select {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin-bottom: 8px;
  font-size: 13px;
}

.palletize-section button { width: 100%; padding: 10px; }

.error {
  margin-top: 12px;
  padding: 8px;
  background: #fce4ec;
  color: #c62828;
  border-radius: 6px;
  font-size: 13px;
}
</style>
