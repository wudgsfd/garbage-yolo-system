<template>
  <div class="article-detail app-card" v-loading="loading">
    <template v-if="article">
      <el-button :icon="ArrowLeft" link @click="$router.push('/knowledge')">返回列表</el-button>
      <h1 class="title">{{ article.title }}</h1>
      <div class="meta">
        <CategoryTag :code="article.categoryCode" :name="article.categoryName" />
        <span><el-icon><View /></el-icon> {{ article.views }} 阅读</span>
        <span>{{ formatTime(article.createdAt) }}</span>
      </div>
      <el-divider />
      <div class="content" v-html="article.content"></div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, View } from '@element-plus/icons-vue'
import CategoryTag from '@/components/CategoryTag.vue'
import { getArticle } from '@/api/knowledge'
import { formatTime } from '@/utils/format'

const route = useRoute()
const loading = ref(false)
const article = ref(null)

async function load() {
  loading.value = true
  try {
    article.value = await getArticle(route.params.id)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped lang="scss">
.article-detail { max-width: 820px; margin: 0 auto; }
.title { margin: 16px 0 12px; font-size: 24px; }
.meta { display: flex; gap: 18px; align-items: center; color: var(--text-sub); }
.content { line-height: 1.9; color: #374151; p { margin: 12px 0; } }
</style>
