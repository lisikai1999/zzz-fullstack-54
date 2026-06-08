<template>
  <div class="app">
    <header class="app-header">
      <h1>装箱码垛规划系统</h1>
      <span class="subtitle">3D Bin Packing & Palletization</span>
    </header>
    <main class="app-main">
      <aside class="sidebar">
        <PackingForm />
      </aside>
      <section class="content">
        <SolutionPanel v-if="store.packingSolutions" />
        <div class="viewers" v-if="store.selectedSolution">
          <div class="viewer-section">
            <h3>装箱方案 3D 视图</h3>
            <div class="box-viewers">
              <BoxViewer3D
                v-for="(box, idx) in store.selectedSolution.boxes"
                :key="idx"
                :packed-box="box"
                :box-index="idx"
              />
            </div>
          </div>
          <div class="viewer-section" v-if="store.palletizationResult">
            <h3>托盘码垛视图</h3>
            <PalletViewer3D :result="store.palletizationResult" />
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { usePackingStore } from './stores/packingStore'
import PackingForm from './components/PackingForm.vue'
import SolutionPanel from './components/SolutionPanel.vue'
import BoxViewer3D from './components/BoxViewer3D.vue'
import PalletViewer3D from './components/PalletViewer3D.vue'

const store = usePackingStore()

onMounted(async () => {
  await Promise.all([
    store.fetchProducts(),
    store.fetchBoxTypes(),
    store.fetchPalletSpecs(),
  ])
})
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f7fa;
  color: #333;
}

.app-header {
  background: linear-gradient(135deg, #1a73e8, #0d47a1);
  color: white;
  padding: 16px 24px;
  display: flex;
  align-items: baseline;
  gap: 16px;
}

.app-header h1 { font-size: 20px; font-weight: 600; }
.app-header .subtitle { font-size: 13px; opacity: 0.8; }

.app-main {
  display: flex;
  min-height: calc(100vh - 56px);
}

.sidebar {
  width: 340px;
  min-width: 340px;
  background: white;
  border-right: 1px solid #e0e0e0;
  padding: 20px;
  overflow-y: auto;
  max-height: calc(100vh - 56px);
}

.content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  max-height: calc(100vh - 56px);
}

.viewers {
  margin-top: 20px;
}

.viewer-section {
  margin-bottom: 24px;
}

.viewer-section h3 {
  font-size: 16px;
  margin-bottom: 12px;
  color: #1a73e8;
}

.box-viewers {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
  gap: 16px;
}

button {
  cursor: pointer;
  border: none;
  border-radius: 6px;
  padding: 8px 16px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s;
}

button.primary {
  background: #1a73e8;
  color: white;
}

button.primary:hover { background: #1557b0; }
button.primary:disabled { background: #ccc; cursor: not-allowed; }

button.secondary {
  background: #e8f0fe;
  color: #1a73e8;
}

button.secondary:hover { background: #d2e3fc; }
</style>
