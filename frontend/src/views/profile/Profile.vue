<template>
  <div class="profile-page">
    <div class="app-card">
      <h3 class="section-title">个人资料</h3>
      <div class="profile-grid">
        <div class="avatar-side">
          <el-avatar :size="92" :src="form.avatar">{{ form.nickname?.slice(0, 1) }}</el-avatar>
          <div class="points">积分：{{ userStore.info?.points ?? 0 }}</div>
        </div>
        <el-form ref="formRef" :model="form" label-position="top" class="info-form">
          <el-form-item label="账号"><el-input :model-value="userStore.info?.username" disabled /></el-form-item>
          <el-form-item label="昵称"><el-input v-model="form.nickname" /></el-form-item>
          <el-form-item label="手机号"><el-input v-model="form.phone" /></el-form-item>
          <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
          <el-form-item label="头像地址"><el-input v-model="form.avatar" placeholder="可选，头像图片 URL" /></el-form-item>
          <el-button type="primary" :loading="saving" @click="saveProfile">保存资料</el-button>
        </el-form>
      </div>
    </div>

    <div class="app-card">
      <h3 class="section-title">修改密码</h3>
      <el-form ref="pwdRef" :model="pwd" :rules="pwdRules" label-position="top" class="info-form">
        <el-form-item label="原密码" prop="oldPassword">
          <el-input v-model="pwd.oldPassword" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="pwd.newPassword" type="password" show-password />
        </el-form-item>
        <el-button type="primary" :loading="pwdSaving" @click="savePassword">更新密码</el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { updateProfile, changePassword } from '@/api/auth'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const formRef = ref()
const pwdRef = ref()
const saving = ref(false)
const pwdSaving = ref(false)

const form = reactive({ nickname: '', phone: '', email: '', avatar: '' })
const pwd = reactive({ oldPassword: '', newPassword: '' })
const pwdRules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [{ required: true, min: 6, message: '新密码不少于 6 位', trigger: 'blur' }]
}

onMounted(() => {
  const info = userStore.info || {}
  form.nickname = info.nickname || ''
  form.phone = info.phone || ''
  form.email = info.email || ''
  form.avatar = info.avatar || ''
})

async function saveProfile() {
  saving.value = true
  try {
    const info = await updateProfile(form)
    userStore.setInfo(info)
    ElMessage.success('资料已更新')
  } finally {
    saving.value = false
  }
}

async function savePassword() {
  await pwdRef.value.validate()
  pwdSaving.value = true
  try {
    await changePassword(pwd)
    ElMessage.success('密码修改成功')
    pwd.oldPassword = ''
    pwd.newPassword = ''
  } finally {
    pwdSaving.value = false
  }
}
</script>

<style scoped lang="scss">
.profile-page { display: grid; gap: 20px; max-width: 860px; }
.section-title { margin: 0 0 18px; font-size: 16px; }
.profile-grid { display: flex; gap: 30px; }
.avatar-side { display: flex; flex-direction: column; align-items: center; gap: 14px; width: 160px; }
.points { color: var(--primary); font-weight: 600; }
.info-form { flex: 1; max-width: 480px; }
</style>
