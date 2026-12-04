<template>
  <div class="detect-page">
    <div class="app-card upload-side">
      <div class="title-row">
        <h3 class="section-title">上传垃圾图片</h3>
        <el-select :model-value="activeKey" size="small" style="width: 150px" @change="onSwitchModel">
          <el-option v-for="m in models" :key="m.key" :label="m.name" :value="m.key" />
        </el-select>
      </div>
      <div
        class="dropzone"
        :class="{ dragover: dragOver }"
        @click="pickFile"
        @dragover.prevent="dragOver = true"
        @dragleave="dragOver = false"
        @drop.prevent="onDrop"
      >
        <input ref="fileInput" type="file" accept="image/jpeg,image/png,image/webp" hidden @change="onPicked" />
        <template v-if="!previewUrl">
          <el-icon :size="40" color="#2E9E5B"><UploadFilled /></el-icon>
          <p>点击选择或拖拽图片到此处</p>
          <span>支持 jpg / jpeg / png / webp，不超过 10MB</span>
        </template>
        <img v-else :src="previewUrl" class="preview" alt="待识别图片" />
      </div>

      <div class="actions">
        <el-button type="primary" :loading="loading" :disabled="!file" @click="onDetect">
          <el-icon><Aim /></el-icon> 开始识别
        </el-button>
        <el-button @click="reset" :disabled="!file && !result">重置</el-button>
      </div>
    </div>

    <div class="app-card result-side">
      <div class="title-row">
        <h3 class="section-title">识别结果</h3>
        <el-tag v-if="mode && mode !== 'mock'" :type="engineMode(mode).type" round>{{ engineMode(mode).label }}</el-tag>
      </div>
      <div v-if="!result" class="empty">
        <el-icon :size="46" color="#D1D5DB"><Picture /></el-icon>
        <p>上传图片后，这里将展示识别结果与标注框</p>
      </div>

      <template v-else>
        <div class="compare">
          <figure>
            <figcaption>原图</figcaption>
            <img :src="imgUrl(result.imageUrl)" />
          </figure>
          <figure>
            <figcaption>标注结果</figcaption>
            <img :src="imgUrl(result.resultUrl)" />
          </figure>
        </div>

        <div class="main-category" :style="{ borderLeftColor: result.category?.color }">
          <div>
            <div class="cat-name">{{ result.category?.name || '未识别到目标' }}</div>
            <div class="cat-tip">{{ tipText }}</div>
          </div>
          <div class="conf">
            <span class="num">{{ formatConfidence(result.category?.confidence) }}</span>
            <el-progress :percentage="percent(result.category?.confidence)" :color="result.category?.color" />
          </div>
        </div>

        <div class="meta-row">
          <el-tag>目标数量：{{ result.boxesCount }}</el-tag>
          <el-tag v-for="it in result.items" :key="it.box.x1 + it.box.y1" :color="colorOf(it.categoryCode)" effect="dark" round>
            {{ it.categoryName }} {{ formatConfidence(it.confidence) }}
          </el-tag>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { detectImage, getModels, switchModel } from '@/api/detect'
import { useDictStore } from '@/stores/dict'
import { formatConfidence, imgUrl, engineMode } from '@/utils/format'

const dict = useDictStore()
dict.fetchCategories()

const file = ref(null)
const previewUrl = ref('')
const loading = ref(false)
const dragOver = ref(false)
const result = ref(null)
const mode = ref('')
const models = ref([])
const activeKey = ref('')
const fileInput = ref()

async function loadModels() {
  try {
    const res = await getModels()
    models.value = res.models || []
    activeKey.value = res.activeKey
    mode.value = res.activeModel?.mode || ''
  } catch (e) { /* 忽略 */ }
}

async function onSwitchModel(key) {
  try {
    const res = await switchModel(key)
    models.value = res.models || []
    activeKey.value = res.activeKey
    mode.value = res.activeModel?.mode || ''
    ElMessage.success(`已切换至 ${res.activeModel?.name || '检测模型'}`)
  } catch (e) { /* 拦截器已提示 */ }
}

onMounted(loadModels)

const tipText = computed(() => {
  const c = result.value?.category?.code
  return dict.getCategory(c)?.disposalTip || '请按当地垃圾分类规范投放。'
})

function colorOf(code) {
  return dict.getCategory(code)?.color || '#6B7280'
}

function percent(v) {
  return v === null || v === undefined ? 0 : Math.round(v * 100)
}

function pickFile() {
  fileInput.value?.click()
}

function onPicked(e) {
  const f = e.target.files?.[0]
  if (f) setFile(f)
}

function onDrop(e) {
  const f = e.dataTransfer.files?.[0]
  if (f) setFile(f)
}

function setFile(f) {
  file.value = f
  previewUrl.value = URL.createObjectURL(f)
  result.value = null
}

async function onDetect() {
  if (!file.value) return ElMessage.warning('请先选择图片')
  loading.value = true
  try {
    result.value = await detectImage(file.value)
    mode.value = result.value.mode || mode.value
    ElMessage.success('识别完成，记录已保存')
  } catch (e) {
    // 拦截器已提示
  } finally {
    loading.value = false
  }
}

function reset() {
  file.value = null
  previewUrl.value = ''
  result.value = null
  if (fileInput.value) fileInput.value.value = ''
}
</script>

<style scoped lang="scss">
.detect-page {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 20px;
}
.section-title { margin: 0; font-size: 16px; }
.title-row { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
.dropzone {
  border: 2px dashed #CBD5E1;
  border-radius: var(--radius);
  min-height: 280px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 10px; cursor: pointer; color: var(--text-sub);
  p { margin: 6px 0 0; } span { font-size: 12px; }
  &.dragover { border-color: var(--primary); background: rgba(46,158,91,0.06); }
  .preview { max-width: 100%; max-height: 260px; border-radius: 10px; }
}
.actions { margin-top: 16px; display: flex; gap: 12px; }
.compare { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
figure { margin: 0; figcaption { color: var(--text-sub); margin-bottom: 8px; }
  img { width: 100%; border-radius: 10px; background: #F1F5F9; } }
.main-category {
  margin-top: 18px; padding: 16px 18px; border-left: 4px solid var(--primary);
  background: #F8FAFC; border-radius: 10px; display: flex; justify-content: space-between; gap: 20px;
  .cat-name { font-size: 20px; font-weight: 700; }
  .cat-tip { color: var(--text-sub); margin-top: 6px; max-width: 420px; }
  .conf { width: 200px; .num { font-size: 18px; font-weight: 700; } }
}
.meta-row { margin-top: 16px; display: flex; flex-wrap: wrap; gap: 10px; }
.empty { height: 300px; display: flex; flex-direction: column; align-items: center; justify-content: center; color: var(--text-sub); gap: 12px; }
@media (max-width: 900px) {
  .detect-page { grid-template-columns: 1fr; }
}
</style>
