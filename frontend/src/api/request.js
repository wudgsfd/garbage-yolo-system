import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const request = axios.create({
  baseURL: '/api',
  timeout: 20000
})

// 请求拦截：注入 JWT Bearer Token
request.interceptors.request.use((config) => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config
})

// 响应拦截：统一拆包、错误提示、401 跳登录
request.interceptors.response.use(
  (response) => {
    const res = response.data
    // 文件流等非标准结构直接返回
    if (res === undefined || res === null || typeof res !== 'object') return res
    if (res.code === 200) {
      return res.data
    }
    ElMessage.error(res.message || '请求失败')
    return Promise.reject(new Error(res.message || '请求失败'))
  },
  (error) => {
    const status = error.response?.status
    const res = error.response?.data
    if (status === 401) {
      const userStore = useUserStore()
      userStore.logout()
      router.push('/login')
      ElMessage.error('登录已失效，请重新登录')
    } else {
      ElMessage.error(res?.message || error.message || '网络异常，请稍后重试')
    }
    return Promise.reject(error)
  }
)

export default request
