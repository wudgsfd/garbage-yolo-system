import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  { path: '/login', name: 'Login', component: () => import('@/views/login/Login.vue'), meta: { public: true } },
  { path: '/register', name: 'Register', component: () => import('@/views/register/Register.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('@/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/dashboard/Dashboard.vue'), meta: { title: '统计看板', icon: 'DataAnalysis' } },
      { path: 'detect', name: 'Detect', component: () => import('@/views/detect/Detect.vue'), meta: { title: '识别工作台', icon: 'Camera' } },
      { path: 'camera', name: 'Camera', component: () => import('@/views/camera/Camera.vue'), meta: { title: '摄像头识别', icon: 'VideoCamera' } },
      { path: 'records', name: 'Records', component: () => import('@/views/records/Records.vue'), meta: { title: '历史记录', icon: 'DocumentList' } },
      { path: 'knowledge', name: 'Knowledge', component: () => import('@/views/knowledge/Knowledge.vue'), meta: { title: '分类知识库', icon: 'Reading', public: true } },
      { path: 'knowledge/:id', name: 'ArticleDetail', component: () => import('@/views/knowledge/ArticleDetail.vue'), meta: { title: '文章详情', public: true } },
      { path: 'profile', name: 'Profile', component: () => import('@/views/profile/Profile.vue'), meta: { title: '个人中心', icon: 'User' } },
      { path: 'admin/users', name: 'AdminUsers', component: () => import('@/views/admin/Users.vue'), meta: { title: '用户管理', icon: 'UserFilled', roles: ['admin'] } },
      { path: 'admin/records', name: 'AdminRecords', component: () => import('@/views/admin/AdminRecords.vue'), meta: { title: '全局记录', icon: 'Files', roles: ['admin'] } },
      { path: 'admin/articles', name: 'AdminArticles', component: () => import('@/views/admin/Articles.vue'), meta: { title: '内容管理', icon: 'Document', roles: ['admin'] } }
    ]
  },
  { path: '/403', name: 'Forbidden', component: () => import('@/views/error/Forbidden.vue'), meta: { public: true } },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('@/views/error/NotFound.vue'), meta: { public: true } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫：登录拦截 + 角色拦截
router.beforeEach((to) => {
  const userStore = useUserStore()
  if (to.meta.public) return true

  if (!userStore.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (to.meta.roles && !to.meta.roles.includes(userStore.info?.role)) {
    return { path: '/403' }
  }
  return true
})

export default router
