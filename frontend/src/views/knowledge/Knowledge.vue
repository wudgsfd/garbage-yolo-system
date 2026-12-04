<template>
  <div class="knowledge-page">
    <!-- 四分类入口卡片 -->
    <div class="cat-cards">
      <div v-for="c in dict.categories" :key="c.code" class="cat-card"
        :style="{ '--cc': c.color }" @click="toggleFilter(c.code)">
        <div class="cat-head">
          <span class="dot" :style="{ background: c.color }"></span>
          <span class="cat-name">{{ c.name }}</span>
        </div>
        <p class="desc">{{ c.description }}</p>
        <div class="examples">
          <el-tag v-for="ex in c.examples.slice(0, 4)" :key="ex" size="small" round>{{ ex }}</el-tag>
        </div>
      </div>
    </div>

    <div class="app-card">
      <div class="list-head">
        <h3 class="section-title">分类知识文章</h3>
        <el-input v-model="keyword" placeholder="搜索标题 / 摘要" clearable style="width: 240px" @keyup.enter="load" />
      </div>

      <div v-loading="loading" class="article-list">
        <div v-for="a in articles" :key="a.id" class="article-item" @click="$router.push(`/knowledge/${a.id}`)">
          <div class="cover" :style="{ background: a.categoryColor || '#E5E7EB' }">
            <el-icon :size="30" color="#fff"><Reading /></el-icon>
          </div>
          <div class="info">
            <div class="title">{{ a.title }}</div>
            <div class="summary">{{ a.summary }}</div>
            <div class="meta">
              <CategoryTag :code="a.categoryCode" :name="a.categoryName" />
              <span><el-icon><View /></el-icon> {{ a.views }} 阅读</span>
              <span>{{ formatTime(a.createdAt) }}</span>
            </div>
          </div>
        </div>
        <el-empty v-if="!loading && articles.length === 0" description="暂无相关文章" />
      </div>

      <el-pagination class="pager" layout="total, prev, pager, next" :total="total"
        v-model:current-page="page" :page-size="pageSize" @current-change="load" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import CategoryTag from '@/components/CategoryTag.vue'
import { listArticles } from '@/api/knowledge'
import { useDictStore } from '@/stores/dict'
import { formatTime } from '@/utils/format'

const dict = useDictStore()
const loading = ref(false)
const articles = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 9
const keyword = ref('')
const activeCode = ref('')

function toggleFilter(code) {
  activeCode.value = activeCode.value === code ? '' : code
  page.value = 1
  load()
}

async function load() {
  loading.value = true
  try {
    const res = await listArticles({
      page: page.value, pageSize,
      categoryCode: activeCode.value || undefined,
      keyword: keyword.value || undefined
    })
    articles.value = res.list
    total.value = res.total
  } finally {
    loading.value = false
  }
}

onMounted(() => { dict.fetchCategories(); load() })
</script>

<style scoped lang="scss">
.cat-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 18px;
  margin-bottom: 20px;
}
.cat-card {
  background: #fff; border-radius: var(--radius); box-shadow: var(--shadow-card);
  padding: 20px; border-top: 3px solid var(--cc); cursor: pointer; transition: transform 0.15s;
  &:hover { transform: translateY(-3px); }
  .cat-head { display: flex; align-items: center; gap: 8px; font-weight: 600; font-size: 16px; }
  .dot { width: 12px; height: 12px; border-radius: 50%; }
  .desc { color: var(--text-sub); margin: 10px 0; min-height: 44px; }
  .examples { display: flex; flex-wrap: wrap; gap: 6px; }
}
.list-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.section-title { margin: 0; font-size: 16px; }
.article-list { display: flex; flex-direction: column; gap: 16px; }
.article-item { display: flex; gap: 16px; padding: 14px; border-radius: 12px; cursor: pointer;
  &:hover { background: #F8FAFC; }
  .cover { width: 110px; height: 84px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .info { flex: 1; }
  .title { font-weight: 600; font-size: 15px; margin-bottom: 6px; }
  .summary { color: var(--text-sub); font-size: 13px; margin-bottom: 8px; }
  .meta { display: flex; gap: 16px; align-items: center; color: var(--text-sub); font-size: 12px; }
}
.pager { margin-top: 18px; justify-content: flex-end; }
</style>
