<template>
  <div class="stat-card" :style="{ '--accent': accent }">
    <div class="stat-icon"><el-icon :size="26"><component :is="icon" /></el-icon></div>
    <div class="stat-body">
      <div class="stat-value">{{ value }}</div>
      <div class="stat-label">{{ label }}</div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  label: { type: String, default: '' },
  value: { type: [String, Number], default: 0 },
  icon: { type: String, default: 'DataAnalysis' },
  accent: { type: String, default: '#2E9E5B' }
})
</script>

<style scoped lang="scss">
.stat-card {
  background: #fff;
  border-radius: var(--radius);
  box-shadow: var(--shadow-card);
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  .stat-icon {
    width: 52px; height: 52px; border-radius: 14px;
    background: color-mix(in srgb, var(--accent) 14%, #fff);
    color: var(--accent);
    display: flex; align-items: center; justify-content: center;
  }
  .stat-value { font-size: 26px; font-weight: 700; color: var(--text-main); }
  .stat-label { color: var(--text-sub); margin-top: 2px; }
}
</style>
