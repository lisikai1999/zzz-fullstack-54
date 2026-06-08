<template>
  <div class="pallet-viewer">
    <div class="viewer-info">
      <div class="info-grid">
        <div class="info-item">
          <span class="info-label">托盘尺寸</span>
          <span class="info-value">{{ palletDims[0] }}×{{ palletDims[1] }}mm</span>
        </div>
        <div class="info-item">
          <span class="info-label">总高度</span>
          <span class="info-value">{{ result.total_height.toFixed(0) }}/{{ palletDims[2] }}mm</span>
        </div>
        <div class="info-item">
          <span class="info-label">总重量</span>
          <span class="info-value">{{ (result.total_weight / 1000).toFixed(1) }}kg</span>
        </div>
        <div class="info-item">
          <span class="info-label">重心(重量加权)</span>
          <span class="info-value">({{ result.cog[0].toFixed(0) }}, {{ result.cog[1].toFixed(0) }}, {{ result.cog[2].toFixed(0) }})</span>
        </div>
        <div class="info-item">
          <span class="info-label">稳定性</span>
          <span class="info-value" :class="result.stability_ok ? 'stable' : 'unstable'">
            {{ result.stability_ok ? '稳定' : '不稳定' }}
          </span>
        </div>
      </div>
    </div>

    <div class="canvas-container" ref="containerRef"></div>

    <div class="layer-controls">
      <button class="secondary" @click="handlePlay">
        {{ isPlaying ? '暂停' : '播放动画' }}
      </button>
      <button class="secondary" @click="handleReset">重置</button>
      <div class="layer-slider">
        <label>显示层数: {{ currentLayer }} / {{ totalLayers }}</label>
        <input type="range" min="0" :max="totalLayers" v-model.number="currentLayer" @input="renderLayers" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onBeforeUnmount, nextTick, computed } from 'vue'
import { useThreeScene } from '../composables/useThreeScene'

const props = defineProps({
  result: { type: Object, required: true },
})

const containerRef = ref(null)
const { addBox, addWireframeBox, clearScene, fitCamera } = useThreeScene(containerRef)

const totalLayers = computed(() => props.result.layers.length)
const currentLayer = ref(0)
const isPlaying = ref(false)
let intervalId = null

const palletDims = computed(() => {
  if (props.result.pallet_dimensions && props.result.pallet_dimensions.length === 3) {
    return props.result.pallet_dimensions
  }
  return [1200, 800, 1800]
})

const layerColors = ['#4caf50', '#2196f3', '#ff9800', '#9c27b0', '#f44336', '#00bcd4', '#795548', '#607d8b']

function renderLayers() {
  nextTick(() => {
    clearScene()

    const [pL, pW] = palletDims.value
    addWireframeBox([0, 0, 0], [pL, pW, 10], 0x8d6e63)

    for (let i = 0; i < currentLayer.value; i++) {
      const layer = props.result.layers[i]
      if (!layer) continue
      const color = layerColors[i % layerColors.length]
      for (const box of layer.boxes) {
        addBox(box.position, box.dimensions, color, 0.75)
      }
    }

    fitCamera(Math.max(pL, pW))
  })
}

function handlePlay() {
  if (isPlaying.value) {
    clearInterval(intervalId)
    isPlaying.value = false
    return
  }
  isPlaying.value = true
  currentLayer.value = 0
  intervalId = setInterval(() => {
    if (currentLayer.value < totalLayers.value) {
      currentLayer.value++
      renderLayers()
    } else {
      clearInterval(intervalId)
      isPlaying.value = false
    }
  }, 1200)
}

function handleReset() {
  clearInterval(intervalId)
  isPlaying.value = false
  currentLayer.value = totalLayers.value
  renderLayers()
}

watch(() => props.result, () => {
  currentLayer.value = totalLayers.value
  renderLayers()
}, { deep: true })

onMounted(() => {
  currentLayer.value = totalLayers.value
  renderLayers()
})

onBeforeUnmount(() => {
  if (intervalId) clearInterval(intervalId)
})
</script>

<style scoped>
.pallet-viewer {
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  overflow: hidden;
  background: white;
}

.viewer-info { padding: 12px 16px; border-bottom: 1px solid #f0f0f0; }

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 12px;
}

.info-item { text-align: center; }
.info-label { display: block; font-size: 11px; color: #888; }
.info-value { display: block; font-size: 14px; font-weight: 600; margin-top: 2px; }
.info-value.stable { color: #2e7d32; }
.info-value.unstable { color: #c62828; }

.canvas-container { width: 100%; height: 450px; }

.layer-controls {
  padding: 12px 16px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.layer-slider {
  flex: 1;
  min-width: 200px;
}

.layer-slider label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.layer-slider input[type="range"] {
  width: 100%;
}
</style>
