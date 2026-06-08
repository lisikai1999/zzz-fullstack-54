<template>
  <div class="box-viewer">
    <div class="viewer-header">
      <span class="box-title">箱{{ boxIndex + 1 }}: {{ packedBox.box_name }}</span>
      <span class="util-badge">利用率 {{ packedBox.utilization_pct.toFixed(1) }}%</span>
    </div>
    <div class="canvas-container" ref="containerRef"></div>
    <div class="item-legend">
      <div v-for="item in packedBox.items" :key="item.product_id + item.position.join()" class="legend-item">
        <span class="color-dot" :style="{ background: item.color }"></span>
        <span class="item-name">{{ item.product_name }}</span>
        <span class="item-dims">{{ item.dimensions[0].toFixed(0) }}×{{ item.dimensions[1].toFixed(0) }}×{{ item.dimensions[2].toFixed(0) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, nextTick } from 'vue'
import { useThreeScene } from '../composables/useThreeScene'

const props = defineProps({
  packedBox: { type: Object, required: true },
  boxIndex: { type: Number, default: 0 },
})

const containerRef = ref(null)
const { addBox, addWireframeBox, clearScene, fitCamera } = useThreeScene(containerRef)

function renderBox() {
  nextTick(() => {
    clearScene()

    const [bl, bw, bh] = props.packedBox.box_dimensions
    addWireframeBox([0, 0, 0], [bl, bw, bh], 0x1a73e8)

    for (const item of props.packedBox.items) {
      addBox(item.position, item.dimensions, item.color, 0.8)
    }

    const maxDim = Math.max(bl, bw, bh)
    fitCamera(maxDim)
  })
}

watch(() => props.packedBox, renderBox, { deep: true })
onMounted(renderBox)
</script>

<style scoped>
.box-viewer {
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  overflow: hidden;
  background: white;
}

.viewer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  border-bottom: 1px solid #f0f0f0;
}

.box-title { font-weight: 600; font-size: 13px; }

.util-badge {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 3px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.canvas-container {
  width: 100%;
  height: 350px;
}

.item-legend {
  padding: 10px 14px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
}

.color-dot {
  width: 10px;
  height: 10px;
  border-radius: 2px;
}

.item-name { color: #555; }
.item-dims { color: #999; }
</style>
