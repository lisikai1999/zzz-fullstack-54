<template>
  <div class="solution-panel">
    <h3>方案对比</h3>
    <div class="solutions-grid">
      <div
        v-for="(solution, idx) in store.packingSolutions"
        :key="idx"
        class="solution-card"
        :class="{ active: store.selectedSolutionIndex === idx }"
        @click="store.selectSolution(idx)"
      >
        <div class="card-header">
          <span class="strategy">{{ strategyLabel(solution.strategy) }}</span>
          <span v-if="store.selectedSolutionIndex === idx" class="selected-badge">当前</span>
        </div>
        <div class="card-metrics">
          <div class="metric">
            <span class="metric-value">{{ solution.total_boxes }}</span>
            <span class="metric-label">箱数</span>
          </div>
          <div class="metric">
            <span class="metric-value">{{ solution.avg_utilization_pct }}%</span>
            <span class="metric-label">利用率</span>
          </div>
          <div class="metric">
            <span class="metric-value">¥{{ solution.total_cost.toFixed(1) }}</span>
            <span class="metric-label">包材费</span>
          </div>
          <div class="metric">
            <span class="metric-value">¥{{ solution.estimated_shipping_cost.toFixed(1) }}</span>
            <span class="metric-label">运费</span>
          </div>
        </div>
        <div class="cost-total">
          总费用: ¥{{ (solution.total_cost + solution.estimated_shipping_cost).toFixed(1) }}
          <span class="cost-savings" v-if="idx > 0">
            {{ costDiff(solution, store.packingSolutions[0]) }}
          </span>
        </div>
        <div class="card-details">
          <div v-for="(box, bIdx) in solution.boxes" :key="bIdx" class="box-summary">
            {{ box.box_name }}: {{ box.items.length }}件, {{ box.utilization_pct.toFixed(0) }}%
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { usePackingStore } from '../stores/packingStore'

const store = usePackingStore()

function strategyLabel(strategy) {
  const labels = {
    minimize_boxes: '最少箱数',
    minimize_cost: '最低成本',
    best_fit: '最佳匹配',
  }
  return labels[strategy] || strategy
}

function costDiff(solution, baseline) {
  const diff = (solution.total_cost + solution.estimated_shipping_cost) -
               (baseline.total_cost + baseline.estimated_shipping_cost)
  if (diff > 0) return `+¥${diff.toFixed(1)}`
  if (diff < 0) return `-¥${Math.abs(diff).toFixed(1)}`
  return ''
}
</script>

<style scoped>
.solution-panel { margin-bottom: 20px; }

.solution-panel h3 {
  font-size: 16px;
  margin-bottom: 12px;
  color: #333;
}

.solutions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
}

.solution-card {
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  padding: 16px;
  cursor: pointer;
  transition: all 0.2s;
  background: white;
}

.solution-card:hover { border-color: #90caf9; }
.solution-card.active { border-color: #1a73e8; box-shadow: 0 2px 8px rgba(26, 115, 232, 0.2); }

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.strategy { font-weight: 600; font-size: 14px; }

.selected-badge {
  background: #1a73e8;
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
}

.card-metrics {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  margin-bottom: 12px;
}

.metric { text-align: center; }
.metric-value { display: block; font-size: 16px; font-weight: 700; color: #1a73e8; }
.metric-label { font-size: 11px; color: #888; }

.cost-total {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 8px 12px;
  font-size: 13px;
  font-weight: 600;
  color: #333;
  margin-bottom: 10px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.cost-savings {
  font-size: 12px;
  font-weight: 500;
  color: #c62828;
}

.card-details { border-top: 1px solid #f0f0f0; padding-top: 8px; }

.box-summary {
  font-size: 12px;
  color: #666;
  padding: 2px 0;
}
</style>
