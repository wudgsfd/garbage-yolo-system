<template>
  <div class="admin-articles">
    <div class="app-card filter-bar">
      <el-input v-model="keyword" placeholder="搜索标题 / 摘要" clearable style="width: 240px" @keyup.enter="load" />
      <el-select v-model="status" placeholder="状态" clearable style="width: 130px">
        <el-option label="已发布" :value="1" />
        <el-option label="草稿" :value="0" />
      </el-select>
      <el-button type="primary" :icon="Search" @click="load">查询</el-button>
      <el-button :icon="Refresh" @click="reset">重置</el-button>
      <el-button type="success" :icon="Plus" @click="openCreate" style="margin-left: auto">发布文章</el-button>
    </div>

    <div class="app-card">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column label="标题" prop="title" min-width="220" show-overflow-tooltip />
        <el-table-column label="分类" width="120">
          <template #default="{ row }">
            <CategoryTag :code="row.categoryCode" :name="row.categoryName" />
          </template>
        </el-table-column>
        <el-table-column label="摘要" prop="summary" min-width="200" show-overflow-tooltip />
        <el-table-column label="阅读量" prop="views" width="90" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" round>
              {{ row.status === 1 ? '已发布' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="160">
          <template #default="{ row }">{{ formatTime(row.createdAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link :type="row.status === 1 ? 'warning' : 'success'" @click="toggleStatus(row)">
              {{ row.status === 1 ? '下架' : '上架' }}
            </el-button>
            <el-button link type="danger" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination class="pager" layout="total, prev, pager, next" :total="total"
        v-model:current-page="page" :page-size="pageSize" @current-change="load" />
    </div>

    <!-- 新建 / 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑文章' : '发布文章'" width="640px">
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="所属分类" prop="categoryId">
          <el-select v-model="form.categoryId" placeholder="选择分类" style="width: 100%">
            <el-option v-for="c in dict.categories" :key="c.code" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="摘要" prop="summary">
          <el-input v-model="form.summary" type="textarea" :rows="2" maxlength="300" show-word-limit />
        </el-form-item>
        <el-form-item label="正文" prop="content">
          <el-input v-model="form.content" type="textarea" :rows="8" placeholder="支持分段文本 / 简单 HTML" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">发布</el-radio>
            <el-radio :value="0">存为草稿</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="onSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh, Plus } from '@element-plus/icons-vue'
import CategoryTag from '@/components/CategoryTag.vue'
import { listArticles, createArticle, updateArticle, setArticleStatus, deleteArticle } from '@/api/admin'
import { useDictStore } from '@/stores/dict'
import { formatTime } from '@/utils/format'

const dict = useDictStore()
const loading = ref(false)
const saving = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const status = ref('')

const dialogVisible = ref(false)
const formRef = ref()
const form = reactive({ id: null, title: '', categoryId: null, summary: '', content: '', status: 1 })
const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入正文', trigger: 'blur' }]
}

async function load() {
  loading.value = true
  try {
    const res = await listArticles({ page: page.value, pageSize, keyword: keyword.value || undefined, status: status.value })
    list.value = res.list
    total.value = res.total
  } finally {
    loading.value = false
  }
}

function reset() {
  keyword.value = ''
  status.value = ''
  page.value = 1
  load()
}

function openCreate() {
  Object.assign(form, { id: null, title: '', categoryId: null, summary: '', content: '', status: 1 })
  dialogVisible.value = true
}

function openEdit(row) {
  Object.assign(form, {
    id: row.id, title: row.title, categoryId: row.categoryId,
    summary: row.summary, content: row.content, status: row.status
  })
  dialogVisible.value = true
}

async function onSave() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (form.id) {
      await updateArticle(form.id, form)
      ElMessage.success('文章已更新')
    } else {
      await createArticle(form)
      ElMessage.success('文章已发布')
    }
    dialogVisible.value = false
    load()
  } finally {
    saving.value = false
  }
}

async function toggleStatus(row) {
  const next = row.status === 1 ? 0 : 1
  await setArticleStatus(row.id, next)
  ElMessage.success(next === 1 ? '已上架' : '已下架')
  load()
}

async function onDelete(row) {
  await ElMessageBox.confirm('确认删除该篇文章吗？', '提示', { type: 'warning' })
  await deleteArticle(row.id)
  ElMessage.success('删除成功')
  load()
}

onMounted(() => { dict.fetchCategories(); load() })
</script>

<style scoped lang="scss">
.filter-bar { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 18px; align-items: center; }
.pager { margin-top: 18px; justify-content: flex-end; }
</style>
