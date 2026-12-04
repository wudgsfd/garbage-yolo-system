<template>
  <div class="admin-records">
    <div class="app-card filter-bar">
      <el-select v-model="query.categoryCode" placeholder="全部类别" clearable style="width: 150px">
        <el-option v-for="c in dict.categories" :key="c.code" :label="c.name" :value="c.code" />
      </el-select>
      <el-input v-model="query.keyword" placeholder="搜索用户名 / 文件名" clearable style="width: 220px" @keyup.enter="load" />
      <el-button type="primary" :icon="Search" @click="load">查询</el-button>
      <el-button :icon="Refresh" @click="reset">重置</el-button>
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
        <el-table-column label="用户" prop="username" width="130" />
        <el-table-column label="类别" width="130">
          <template #default="{ row }">
            <CategoryTag :code="row.categoryCode" :name="row.categoryName" />
          </template>
        </el-table-column>
        <el-table-column label="置信度" width="110">
          <template #default="{ row }">{{ formatConfidence(row.confidence) }}</template>
        </el-table-column>
        <el-table-column label="目标数" prop="boxesCount" width="90" />
        <el-table-column label="来源" width="100">
          <template #default="{ row }">{{ sourceText(row.source) }}</template>
        </el-table-column>
        <el-table-column label="识别时间" width="180">
          <template #default="{ row }">{{ formatTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination class="pager" layout="total, prev, pager, next" :total="total"
        v-model:current-page="query.page" :page-size="query.pageSize" @current-change="load" />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import CategoryTag from '@/components/CategoryTag.vue'
import { listAllRecords, deleteAdminRecord } from '@/api/admin'
import { useDictStore } from '@/stores/dict'
import { formatConfidence, formatTime, imgUrl, sourceText, PLACEHOLDER } from '@/utils/format'

const dict = useDictStore()
const loading = ref(false)
const list = ref([])
const total = ref(0)
const query = reactive({ page: 1, pageSize: 10, categoryCode: '', keyword: '' })

async function load() {
  loading.value = true
  try {
    const res = await listAllRecords(query)
    list.value = res.list
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function reset() {
  query.categoryCode = ''
  query.keyword = ''
  query.page = 1
  load()
}

async function onDelete(row) {
  await ElMessageBox.confirm('确认删除该条全局识别记录吗？', '提示', { type: 'warning' })
  await deleteAdminRecord(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(() => { dict.fetchCategories(); load() })
</script>

<style scoped lang="scss">
.filter-bar { display: flex; gap: 12px; margin-bottom: 18px; }
.thumb { width: 64px; height: 48px; border-radius: 8px; }
.pager { margin-top: 18px; justify-content: flex-end; }
</style>
