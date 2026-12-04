<template>
  <div class="layout">
    <!-- 侧边导航 -->
    <aside class="sidebar" :class="{ collapsed: isCollapsed }">
      <div class="logo">
        <el-icon :size="26" color="#fff"><Collection /></el-icon>
        <span v-show="!isCollapsed" class="logo-text">智慧分类</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        :collapse="isCollapsed"
        background-color="#1F2937"
        text-color="#D1D5DB"
        active-text-color="#34D399"
        class="menu"
      >
        <el-menu-item-group v-for="group in menuGroups" :key="group.title">
          <template #title>{{ group.title }}</template>
          <el-menu-item v-for="item in group.items" :key="item.path" :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>
        </el-menu-item-group>
      </el-menu>
    </aside>

    <!-- 主区域 -->
    <div class="main-wrap">
      <header class="header">
        <div class="header-left">
          <el-icon class="fold-btn" @click="isCollapsed = !isCollapsed">
            <Fold v-if="!isCollapsed" /><Expand v-else />
          </el-icon>
          <span class="page-name">{{ currentTitle }}</span>
        </div>
        <div class="header-right">
          <el-dropdown @command="onCommand">
            <div class="user-chip">
              <el-avatar :size="30" :src="userStore.info?.avatar">
                {{ userStore.nickname?.slice(0, 1) }}
              </el-avatar>
              <span class="nick">{{ userStore.nickname }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <main class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const isCollapsed = ref(false)

const menuDefinition = [
  {
    title: '识别中心',
    items: [
      { path: '/dashboard', title: '统计看板', icon: 'DataAnalysis', roles: ['admin', 'user'] },
      { path: '/detect', title: '识别工作台', icon: 'Camera', roles: ['admin', 'user'] },
      { path: '/camera', title: '摄像头识别', icon: 'VideoCamera', roles: ['admin', 'user'] },
      { path: '/records', title: '历史记录', icon: 'DocumentList', roles: ['admin', 'user'] },
      { path: '/knowledge', title: '分类知识库', icon: 'Reading', roles: ['admin', 'user'] },
      { path: '/profile', title: '个人中心', icon: 'User', roles: ['admin', 'user'] }
    ]
  },
  {
    title: '管理中心',
    items: [
      { path: '/admin/users', title: '用户管理', icon: 'UserFilled', roles: ['admin'] },
      { path: '/admin/records', title: '全局记录', icon: 'Files', roles: ['admin'] },
      { path: '/admin/articles', title: '内容管理', icon: 'Document', roles: ['admin'] }
    ]
  }
]

const menuGroups = computed(() =>
  menuDefinition
    .map((g) => ({
      title: g.title,
      items: g.items.filter((m) => m.roles.includes(userStore.info?.role))
    }))
    .filter((g) => g.items.length > 0)
)

const activeMenu = computed(() => route.path)
const currentTitle = computed(() => route.meta.title || '智慧垃圾分类识别系统')

function onCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped lang="scss">
.layout {
  display: flex;
  height: 100%;
}
.sidebar {
  width: var(--sidebar-width);
  background: #1F2937;
  display: flex;
  flex-direction: column;
  transition: width 0.2s;
  flex-shrink: 0;
  &.collapsed { width: var(--sidebar-collapsed); }
  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0 18px;
    color: #fff;
    font-weight: 600;
    font-size: 17px;
    .logo-text { white-space: nowrap; }
  }
  .menu { border-right: none; flex: 1; }
  :deep(.el-menu-item) { border-radius: 8px; margin: 4px 10px; }
  :deep(.el-menu-item-group__title) {
    color: #6B7280;
    font-size: 12px;
    padding-left: 22px;
    margin-top: 10px;
  }
}
.main-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.header {
  height: 60px;
  background: #fff;
  box-shadow: var(--shadow-card);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 22px;
  .header-left { display: flex; align-items: center; gap: 14px; }
  .fold-btn { cursor: pointer; font-size: 20px; color: var(--text-sub); }
  .page-name { font-size: 16px; font-weight: 600; }
  .user-chip { display: flex; align-items: center; gap: 8px; cursor: pointer; }
  .nick { color: var(--text-main); }
}
.content {
  flex: 1;
  padding: 22px;
  overflow-y: auto;
}
.fade-enter-active, .fade-leave-active { transition: opacity 0.15s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

@media (max-width: 768px) {
  .sidebar { position: fixed; z-index: 20; height: 100%; }
  .content { padding: 14px; }
}
</style>
