<template>
  <div class="admin-users">
    <div class="app-card filter-bar">
      <el-input v-model="keyword" placeholder="搜索账号 / 昵称 / 手机号" clearable style="width: 240px" @keyup.enter="load" />
      <el-select v-model="status" placeholder="状态" clearable style="width: 130px">
        <el-option label="启用" :value="1" />
        <el-option label="禁用" :value="0" />
      </el-select>
      <el-button type="primary" :icon="Search" @click="load">查询</el-button>
      <el-button :icon="Refresh" @click="reset">重置</el-button>
    </div>

    <div class="app-card">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column label="ID" prop="id" width="70" />
        <el-table-column label="账号" prop="username" width="120" />
        <el-table-column label="昵称" prop="nickname" width="130" />
        <el-table-column label="角色" width="110">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'info'" round>
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="手机号" prop="phone" width="140" />
        <el-table-column label="积分" prop="points" width="90" />
        <el-table-column label="记录数" prop="recordCount" width="90" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-switch :model-value="row.status === 1" @change="(v) => toggleStatus(row, v)" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button link type="primary" @click="openRole(row)">调整角色</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination class="pager" layout="total, prev, pager, next" :total="total"
        v-model:current-page="page" :page-size="pageSize" @current-change="load" />
    </div>

    <el-dialog v-model="roleVisible" title="调整角色" width="400px">
      <el-radio-group v-model="roleForm.role">
        <el-radio value="user">普通用户</el-radio>
        <el-radio value="admin">管理员</el-radio>
      </el-radio-group>
      <template #footer>
        <el-button @click="roleVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmRole">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { listUsers, setUserStatus, setUserRole } from '@/api/admin'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const status = ref('')

const roleVisible = ref(false)
const roleForm = reactive({ id: null, role: 'user' })

async function load() {
  loading.value = true
  try {
    const res = await listUsers({ page: page.value, pageSize, keyword: keyword.value || undefined, status: status.value })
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

async function toggleStatus(row, v) {
  try {
    await setUserStatus(row.id, v ? 1 : 0)
    row.status = v ? 1 : 0
    ElMessage.success('状态已更新')
  } catch (e) {
    load()
  }
}

function openRole(row) {
  roleForm.id = row.id
  roleForm.role = row.role
  roleVisible.value = true
}

async function confirmRole() {
  await setUserRole(roleForm.id, roleForm.role)
  ElMessage.success('角色已更新')
  roleVisible.value = false
  load()
}

onMounted(load)
</script>

<style scoped lang="scss">
.filter-bar { display: flex; gap: 12px; margin-bottom: 18px; }
.pager { margin-top: 18px; justify-content: flex-end; }
</style>
