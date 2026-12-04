<template>
  <div class="login-page">
    <div class="login-box">
      <div class="brand">
        <div class="brand-inner">
          <el-icon :size="46" color="#fff"><Collection /></el-icon>
          <h1>智慧垃圾分类识别系统</h1>
        </div>
      </div>

      <div class="form-side">
        <h2>账号登录</h2>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @submit.prevent>
          <el-form-item label="账号" prop="username">
            <el-input v-model="form.username" placeholder="请输入账号" :prefix-icon="User" size="large" />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input v-model="form.password" type="password" placeholder="请输入密码" :prefix-icon="Lock"
              size="large" show-password @keyup.enter="onSubmit" />
          </el-form-item>
          <el-button type="primary" size="large" class="submit" :loading="loading" @click="onSubmit">
            登 录
          </el-button>
        </el-form>
        <div class="register-tip">
          还没有账号？<router-link to="/register">立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

async function onSubmit() {
  await formRef.value.validate()
  loading.value = true
  try {
    await userStore.login(form)
    ElMessage.success('登录成功')
    router.push(route.query.redirect || '/dashboard')
  } catch (e) {
    // 错误提示已在拦截器处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #34D399 0%, #10B981 55%, #2E9E5B 100%);
  padding: 20px;
}
.login-box {
  width: 880px;
  max-width: 100%;
  display: flex;
  background: #fff;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 20px 50px rgba(16, 185, 129, 0.25);
}
.brand {
  flex: 1;
  background: linear-gradient(160deg, #10B981, #0E9F6E);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 34px;
  .brand-inner { text-align: center; h1 { font-size: 23px; margin-top: 18px; line-height: 1.4; } }
}
.form-side {
  flex: 1;
  padding: 44px 38px;
  h2 { margin: 0 0 26px; font-size: 22px; }
  .submit { width: 100%; margin-top: 6px; }
  .register-tip { margin-top: 16px; color: var(--text-sub); }
}
@media (max-width: 768px) {
  .brand { display: none; }
}
</style>
