<template>
  <div class="dashboard">
    <!-- 角色化欢迎横幅 -->
    <div class="welcome" :class="userStore.isAdmin ? 'admin' : 'user'">
      <div>
        <div class="welcome-title">
          {{ userStore.isAdmin ? '全平台数据概览' : '我的识别概览' }}
          <el-tag :type="userStore.isAdmin ? 'danger' : 'success'" round effect="dark" class="role-tag">
            {{ userStore.isAdmin ? '管理员' : '普通用户' }}
          </el-tag>
        </div>
        <div class="welcome-sub">
          你好，{{ userStore.nickname }}！{{ userStore.isAdmin ? '以下为全站垃圾分类识别的整体运行情况。' : '以下是你近期的垃圾分类识别统计与记录。' }}
        </div>
      </div>
      <div class="welcome-side">
        <el-icon :size="40"><DataAnalysis /></el-icon>
      </div>
    </div>

    <!-- 指标卡 -->
    <div class="cards">
      <StatCard v-for="c in cards" :key="c.label" :label="c.label" :value="c.value" :icon="c.icon" :accent="c.color" />
    </div>

    <!-- 检测引擎说明卡 -->
    <div class="engine-card app-card">
      <div class="engine-top">
        <div class="engine-left">
          <div class="engine-icon"><el-icon :size="24"><Cpu /></el-icon></div>
          <div>
            <div class="engine-name">{{ engine.name || '检测引擎' }}</div>
            <div class="engine-sub">{{ engine.family }} · 垃圾四分类实时检测</div>
          </div>
        </div>
        <div class="engine-switch">
          <span class="switch-label">切换模型</span>
          <el-select :model-value="engine.key" size="default" style="width: 200px" @change="onSwitchModel">
            <el-option v-for="m in models" :key="m.key" :label="m.name" :value="m.key" />
          </el-select>
        </div>
      </div>
      <div class="engine-desc">{{ engine.desc }}</div>
      <div class="engine-meta">
        <div class="meta-item">
          <span class="m-label">推理模式</span>
          <el-tag :type="engineMode(engine.mode).type" round size="small">{{ engineMode(engine.mode).label }}</el-tag>
        </div>
        <div class="meta-item"><span class="m-label">模型规模</span><span>{{ engine.scale || '--' }}</span></div>
        <div class="meta-item"><span class="m-label">参数量</span><span>{{ engine.params || '--' }}</span></div>
        <div class="meta-item"><span class="m-label">mAP</span><span>{{ engine.mAP || '--' }}</span></div>
        <div class="meta-item"><span class="m-label">推理速度</span><span>{{ engine.speed || '--' }}</span></div>
        <div class="meta-item"><span class="m-label">输入尺寸</span><span>{{ (engine.imgsz || 640) }}×{{ engine.imgsz || 640 }}</span></div>
        <div class="meta-item"><span class="m-label">置信度阈值</span><span>{{ engine.confThreshold ?? 0.25 }}</span></div>
        <div class="meta-item"><span class="m-label">IoU 阈值</span><span>{{ engine.iouThreshold ?? 0.45 }}</span></div>
      </div>
    </div>

    <!-- 图表区 -->
    <div class="charts">
      <div class="app-card chart-box">
        <h3 class="chart-title">四分类占比</h3>
        <div ref="pieRef" class="chart"></div>
      </div>
      <div class="app-card chart-box">
        <h3 class="chart-title">识别来源占比</h3>
        <div ref="sourceRef" class="chart"></div>
      </div>
      <div class="app-card chart-box wide">
        <h3 class="chart-title">近 {{ trendDays }} 日识别趋势</h3>
        <div ref="lineRef" class="chart"></div>
      </div>
      <div class="app-card chart-box wide">
        <h3 class="chart-title">近 {{ trendDays }} 日分类堆叠趋势</h3>
        <div ref="stackRef" class="chart"></div>
      </div>
      <div class="app-card chart-box">
        <h3 class="chart-title">各类别识别排行</h3>
        <div ref="barRef" class="chart"></div>
      </div>
      <div class="app-card chart-box">
        <h3 class="chart-title">置信度分布</h3>
        <div ref="confRef" class="chart"></div>
      </div>
    </div>

    <!-- 底部双栏：最近记录 / 排行或快捷入口 -->
    <div class="bottom">
      <div class="app-card recent">
        <h3 class="chart-title">最近识别记录</h3>
        <el-table :data="recent" v-loading="loading" stripe size="small">
          <el-table-column label="类别" width="120">
            <template #default="{ row }">
              <CategoryTag :code="row.categoryCode" :name="row.categoryName" />
            </template>
          </el-table-column>
          <el-table-column label="置信度" width="100">
            <template #default="{ row }">{{ formatConfidence(row.confidence) }}</template>
          </el-table-column>
          <el-table-column label="来源" width="90">
            <template #default="{ row }">{{ sourceText(row.source) }}</template>
          </el-table-column>
          <el-table-column label="时间" width="160">
            <template #default="{ row }">{{ formatTime(row.createdAt) }}</template>
          </el-table-column>
        </el-table>
      </div>

      <div class="app-card rank">
        <template v-if="userStore.isAdmin">
          <h3 class="chart-title">用户识别排行 Top5</h3>
          <div v-for="(u, i) in rank" :key="u.username" class="rank-row">
            <span class="rank-no" :class="'rank-' + (i + 1)">{{ i + 1 }}</span>
            <span class="rank-name">{{ u.username }}</span>
            <el-progress :percentage="rankPercent(u.count)" :stroke-width="10" :color="rankColor(i)" />
            <span class="rank-count">{{ u.count }} 条</span>
          </div>
        </template>
        <template v-else>
          <h3 class="chart-title">分类指南</h3>
          <div class="tips">
            <div v-for="c in dict.categories" :key="c.code" class="tip-row" @click="$router.push('/knowledge')">
              <span class="dot" :style="{ background: c.color }"></span>
              <div>
                <div class="tip-name">{{ c.name }}</div>
                <div class="tip-desc">{{ c.description }}</div>
              </div>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import StatCard from '@/components/StatCard.vue'
import CategoryTag from '@/components/CategoryTag.vue'
import {
  getOverview, getCategoryPie, getTrend, getTopItems, getConfidenceBuckets,
  getSourcePie, getTrendByCategory, getRecentRecords, getUserRank
} from '@/api/stats'
import { getModels, switchModel } from '@/api/detect'
import { Cpu } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { useDictStore } from '@/stores/dict'
import { formatConfidence, formatTime, sourceText, engineMode } from '@/utils/format'

const userStore = useUserStore()
const dict = useDictStore()
const trendDays = 30
const loading = ref(false)
const overview = ref({})
const recent = ref([])
const rank = ref([])
const cards = ref([])
const models = ref([])
const engine = ref({
  key: '', name: '', family: '', desc: '', scale: '', params: '', mAP: '', speed: '',
  mode: '', imgsz: 640, confThreshold: 0.25, iouThreshold: 0.45,
})

const charts = []
const pieRef = ref(); const sourceRef = ref(); const lineRef = ref()
const stackRef = ref(); const barRef = ref(); const confRef = ref()

function buildCards() {
  const o = overview.value
  const list = [
    { label: '累计识别', value: o.totalRecords ?? 0, icon: 'Search', color: '#2E9E5B' },
    { label: '今日新增', value: o.todayCount ?? 0, icon: 'AlarmClock', color: '#3B82F6' },
    { label: '覆盖类别', value: o.categoryCount ?? 0, icon: 'Grid', color: '#F59E0B' },
    { label: '识别目标', value: o.targetTotal ?? 0, icon: 'Box', color: '#8B5CF6' },
    { label: '平均置信度', value: formatConfidence(o.avgConfidence), icon: 'TrendCharts', color: '#06B6D4' }
  ]
  if (userStore.isAdmin) {
    list.push({ label: '注册用户', value: o.totalUsers ?? 0, icon: 'UserFilled', color: '#EF4444' })
  } else {
    list.push({ label: '我的积分', value: userStore.info?.points ?? 0, icon: 'Star', color: '#F59E0B' })
  }
  cards.value = list
}

function initChart(el, option) {
  if (!el) return null
  const chart = echarts.init(el)
  chart.setOption(option)
  charts.push(chart)
  return chart
}

async function loadPie() {
  const data = await getCategoryPie()
  initChart(pieRef.value, {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['40%', '66%'], center: ['50%', '45%'],
      label: { formatter: '{b}\n{d}%' },
      data: data.map((d) => ({ name: d.name, value: d.count, itemStyle: { color: d.color } }))
    }]
  })
}

async function loadSource() {
  const data = await getSourcePie()
  initChart(sourceRef.value, {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie', radius: ['45%', '68%'], center: ['50%', '45%'],
      label: { formatter: '{b}\n{d}%' },
      data: data.map((d) => ({ name: d.name, value: d.count, itemStyle: { color: d.color } }))
    }]
  })
}

async function loadLine() {
  const data = await getTrend(trendDays)
  initChart(lineRef.value, {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: data.map((d) => d.date.slice(5)), boundaryGap: false },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      type: 'line', smooth: true, data: data.map((d) => d.count),
      areaStyle: { color: 'rgba(46,158,91,0.18)' },
      lineStyle: { color: '#2E9E5B' }, itemStyle: { color: '#2E9E5B' }
    }]
  })
}

async function loadStack() {
  const data = await getTrendByCategory(trendDays)
  initChart(stackRef.value, {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { bottom: 0, data: data.categories.map((c) => c.name) },
    grid: { left: 40, right: 20, top: 20, bottom: 40 },
    xAxis: { type: 'category', data: data.dates.map((d) => d.slice(5)) },
    yAxis: { type: 'value', minInterval: 1 },
    series: data.categories.map((c) => ({
      name: c.name, type: 'bar', stack: 'total',
      itemStyle: { color: c.color },
      emphasis: { focus: 'series' },
      data: data.series[c.code]
    }))
  })
}

async function loadBar() {
  const data = await getTopItems()
  initChart(barRef.value, {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: data.map((d) => d.categoryName) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      type: 'bar', data: data.map((d) => d.count), barWidth: '45%',
      itemStyle: { color: '#34D399', borderRadius: [6, 6, 0, 0] }
    }]
  })
}

async function loadConf() {
  const data = await getConfidenceBuckets()
  initChart(confRef.value, {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    xAxis: { type: 'category', data: data.map((d) => d.range) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      type: 'bar', data: data.map((d) => d.count), barWidth: '50%',
      itemStyle: { color: '#8B5CF6', borderRadius: [6, 6, 0, 0] }
    }]
  })
}

function rankPercent(count) {
  const max = Math.max(...rank.value.map((r) => r.count), 1)
  return Math.round((count / max) * 100)
}
function rankColor(i) {
  return ['#EF4444', '#F59E0B', '#3B82F6', '#6B7280', '#6B7280'][i]
}

async function loadModels() {
  try {
    const res = await getModels()
    models.value = res.models || []
    engine.value = { ...engine.value, ...res.activeModel }
  } catch (e) { /* 忽略 */ }
}

async function onSwitchModel(key) {
  try {
    const res = await switchModel(key)
    models.value = res.models || []
    engine.value = { ...engine.value, ...res.activeModel }
    ElMessage.success(`已切换至 ${engine.value.name}`)
  } catch (e) { /* 拦截器已提示 */ }
}

function onResize() {
  charts.forEach((c) => c.resize())
}

onMounted(async () => {
  loading.value = true
  dict.fetchCategories()
  loadModels()
  overview.value = await getOverview()
  buildCards()
  const [recentRes, rankRes] = await Promise.all([getRecentRecords(), userStore.isAdmin ? getUserRank() : []])
  recent.value = recentRes
  rank.value = rankRes || []
  await nextTick()
  await Promise.all([loadPie(), loadSource(), loadLine(), loadStack(), loadBar(), loadConf()])
  window.addEventListener('resize', onResize)
  loading.value = false
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  charts.forEach((c) => c.dispose())
})
</script>

<style scoped lang="scss">
.welcome {
  border-radius: var(--radius);
  padding: 22px 26px;
  margin-bottom: 20px;
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #10B981, #34D399);
  &.admin { background: linear-gradient(135deg, #334155, #475569); }
  .welcome-title { font-size: 22px; font-weight: 700; display: flex; align-items: center; gap: 12px; }
  .role-tag { margin-left: 4px; }
  .welcome-sub { margin-top: 8px; opacity: 0.92; }
}
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 18px;
  margin-bottom: 20px;
}
.engine-card {
  margin-bottom: 20px; padding: 18px 22px;
  background: linear-gradient(135deg, #F0FDF4, #ECFDF5);
  border: 1px solid #BBF7D0;
  .engine-top { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }
  .engine-left { display: flex; align-items: center; gap: 14px; }
  .engine-icon {
    width: 46px; height: 46px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
    color: #fff; background: linear-gradient(135deg, #2E9E5B, #10B981);
  }
  .engine-name { font-size: 17px; font-weight: 700; color: #166534; }
  .engine-sub { color: var(--text-sub); font-size: 13px; margin-top: 3px; }
  .engine-switch { display: flex; align-items: center; gap: 10px; }
  .switch-label { color: var(--text-sub); font-size: 13px; }
  .engine-desc { color: #475569; font-size: 13px; margin: 12px 0 14px; }
  .engine-meta { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 14px 20px; }
  .meta-item { display: flex; flex-direction: column; gap: 6px; }
  .m-label { color: var(--text-sub); font-size: 12px; }
}
.charts {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
  margin-bottom: 20px;
}
.chart-box { .chart { height: 280px; } }
.chart-box.wide { grid-column: span 2; }
.chart-title { margin: 0 0 12px; font-size: 16px; }
.bottom {
  display: grid;
  grid-template-columns: 3fr 2fr;
  gap: 18px;
}
.rank-row {
  display: grid;
  grid-template-columns: 28px 1fr 1.6fr 60px;
  gap: 12px;
  align-items: center;
  margin: 16px 0;
  .rank-no {
    width: 24px; height: 24px; border-radius: 50%; text-align: center; line-height: 24px;
    color: #fff; font-size: 13px; background: #9CA3AF;
    &.rank-1 { background: #EF4444; } &.rank-2 { background: #F59E0B; } &.rank-3 { background: #3B82F6; }
  }
  .rank-count { color: var(--text-sub); font-size: 13px; }
}
.tips { display: flex; flex-direction: column; gap: 14px; }
.tip-row { display: flex; gap: 12px; cursor: pointer; padding: 8px; border-radius: 10px;
  &:hover { background: #F8FAFC; }
  .dot { width: 12px; height: 12px; border-radius: 50%; margin-top: 5px; }
  .tip-name { font-weight: 600; }
  .tip-desc { color: var(--text-sub); font-size: 12px; margin-top: 3px; }
}
@media (max-width: 900px) {
  .charts, .bottom { grid-template-columns: 1fr; }
  .chart-box.wide { grid-column: span 1; }
}
</style>
