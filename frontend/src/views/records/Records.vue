<template>
  <div class="records-page">
    <div class="app-card filter-bar">
      <el-select v-model="query.categoryCode" placeholder="全部类别" clearable style="width: 150px">
        <el-option v-for="c in dict.categories" :key="c.code" :label="c.name" :value="c.code" />
      </el-select>
      <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期"
        end-placeholder="结束日期" value-format="YYYY-MM-DD" style="width: 260px" />
      <el-input v-model="query.keyword" placeholder="搜索文件名 / 类别" clearable style="width: 200px" @keyup.enter="load" />
      <el-button type="primary" :icon="Search" @click="load">查询</el-button>
      <el-button :icon="Refresh" @click="resetQuery">重置</el-button>
    </div>

    <div class="app-card">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column label="缩略图" width="90">
          <template #default="{ row }">
            <el-image :src="imgUrl(row.resultUrl || row.imageUrl)" fit="cover" class="thumb">
              <template #error><img :src="PLACEHOLDER" class="thumb" /></template>
            </el-image>
          </template>
        </el-table-column>
        <el-table-column label="类别" width="130">
          <template #default="{ row }">
            <CategoryTag :code="row.categoryCode" :name="row.categoryName" />
          </template>
        </el-table-column>
        <el-table-column label="置信度" width="110">
          <template #default="{ row }">{{ formatConfidence(row.confidence) }}</template>
        </el-table-column>
        <el-table-column label="目标数" width="90">
          <template #default="{ row }">{{ row.boxesCount }}</template>
        </el-table-column>
        <el-table-column label="来源" width="100">
          <template #default="{ row }">{{ sourceText(row.source) }}</template>
        </el-table-column>
        <el-table-column label="识别时间" width="180">
          <template #default="{ row }">{{ formatTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDetail(row)">详情</el-button>
            <el-button link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination class="pager" layout="total, prev, pager, next" :total="total"
        v-model:current-page="query.page" :page-size="query.pageSize" @current-change="load" />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="识别详情" width="640px">
      <template v-if="current">
        <div class="detail-imgs">
          <figure><figcaption>原图</figcaption><img :src="imgUrl(current.imageUrl)" /></figure>
          <figure><figcaption>标注结果</figcaption><img :src="imgUrl(current.resultUrl)" /></figure>
        </div>
        <el-descriptions :column="2" border style="margin-top: 14px">
          <el-descriptions-item label="主类别">{{ current.categoryName || '--' }}</el-descriptions-item>
          <el-descriptions-item label="置信度">{{ formatConfidence(current.confidence) }}</el-descriptions-item>
          <el-descriptions-item label="目标数量">{{ current.boxesCount }}</el-descriptions-item>
          <el-descriptions-item label="检测模型">{{ current.modelName || 'YOLO 系列' }}</el-descriptions-item>
          <el-descriptions-item label="来源">{{ sourceText(current.source) }}</el-descriptions-item>
          <el-descriptions-item label="识别时间">{{ formatTime(current.createdAt) }}</el-descriptions-item>
        </el-descriptions>
        <div class="detail-items">
          <div v-for="(it, i) in current.items" :key="i" class="item-row">
            <CategoryTag :code="it.categoryCode" :name="it.categoryName" />
            <span>置信度 {{ formatConfidence(it.confidence) }}</span>
          </div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import CategoryTag from '@/components/CategoryTag.vue'
import { listRecords, deleteRecord } from '@/api/record'
import { useDictStore } from '@/stores/dict'
import { formatConfidence, formatTime, imgUrl, sourceText, PLACEHOLDER } from '@/utils/format'

const dict = useDictStore()
const loading = ref(false)
const list = ref([])
const total = ref(0)
const dateRange = ref([])
const query = reactive({ page: 1, pageSize: 10, categoryCode: '', keyword: '' })

const detailVisible = ref(false)
const current = ref(null)

async function load() {
  loading.value = true
  try {
    const params = { ...query }
    if (dateRange.value?.length === 2) {
      params.startDate = dateRange.value[0]
      params.endDate = dateRange.value[1]
    }
    const res = await listRecords(params)
    list.value = res.list
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function resetQuery() {
  query.categoryCode = ''
  query.keyword = ''
  dateRange.value = []
  query.page = 1
  load()
}

function openDetail(row) {
  current.value = row
  detailVisible.value = true
}

async function onDelete(row) {
  await ElMessageBox.confirm('确认删除该条识别记录吗？', '提示', { type: 'warning' })
  await deleteRecord(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(() => { dict.fetchCategories(); load() })
</script>

<style scoped lang="scss">
.filter-bar { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 18px; align-items: center; }
.thumb { width: 64px; height: 48px; border-radius: 8px; }
.pager { margin-top: 18px; justify-content: flex-end; }
.detail-imgs { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
figure { margin: 0; figcaption { color: var(--text-sub); margin-bottom: 6px; } img { width: 100%; border-radius: 10px; } }
.detail-items { margin-top: 14px; display: flex; flex-direction: column; gap: 8px; }
.item-row { display: flex; justify-content: space-between; align-items: center; }
</style>
