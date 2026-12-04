<template>
  <div class="camera-page">
    <div class="app-card cam-card">
      <div class="cam-head">
        <div class="title-row">
          <h3 class="section-title">摄像头实时识别</h3>
          <el-select :model-value="activeKey" size="small" style="width: 150px" @change="onSwitchModel">
            <el-option v-for="m in models" :key="m.key" :label="m.name" :value="m.key" />
          </el-select>
          <el-tag v-if="mode && mode !== 'mock'" :type="engineMode(mode).type" round>{{ engineMode(mode).label }}</el-tag>
        </div>
        <div class="btns">
          <el-button v-if="!streaming" type="primary" :icon="VideoCamera" @click="startCamera">开启摄像头</el-button>
          <el-button v-else type="danger" :icon="VideoPause" @click="stopCamera">关闭摄像头</el-button>
          <el-button :icon="Camera" :disabled="!streaming" @click="capture">截图保存</el-button>
        </div>
      </div>

      <div class="stage">
        <video ref="videoRef" autoplay playsinline muted></video>
        <img v-if="overlayUrl" :src="overlayUrl" class="overlay" alt="识别叠加层" />
        <div v-if="!streaming" class="stage-tip">
          <el-icon :size="44" color="#D1D5DB"><VideoCamera /></el-icon>
          <p>开启摄像头后，将垃圾放入画面即可实时识别</p>
        </div>
      </div>

      <div class="live-items">
        <el-tag v-for="it in liveItems" :key="it.box.x1 + it.box.y1" :color="colorOf(it.categoryCode)" effect="dark" round>
          {{ it.categoryName }} {{ formatConfidence(it.confidence) }}
        </el-tag>
        <span v-if="liveItems.length === 0" class="muted">暂无识别目标</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { VideoCamera, VideoPause, Camera } from '@element-plus/icons-vue'
import { detectFrame, getModels, switchModel } from '@/api/detect'
import { useDictStore } from '@/stores/dict'
import { formatConfidence, engineMode } from '@/utils/format'

const dict = useDictStore()
dict.fetchCategories()

const videoRef = ref()
const streaming = ref(false)
const overlayUrl = ref('')
const liveItems = ref([])
const mode = ref('')
const models = ref([])
const activeKey = ref('')
let stream = null
let timer = null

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

function colorOf(code) {
  return dict.getCategory(code)?.color || '#6B7280'
}

async function startCamera() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } })
    videoRef.value.srcObject = stream
    streaming.value = true
    timer = setInterval(captureFrame, 600)
  } catch (e) {
    ElMessage.error('无法访问摄像头，请检查权限设置')
  }
}

async function captureFrame() {
  const video = videoRef.value
  if (!video || video.readyState < 2) return
  const canvas = document.createElement('canvas')
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
  const ctx = canvas.getContext('2d')
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
  const dataUrl = canvas.toDataURL('image/jpeg', 0.8)
  try {
    const res = await detectFrame(dataUrl, 'camera')
    liveItems.value = res.items || []
    overlayUrl.value = res.resultImage || ''
    if (res.mode) mode.value = res.mode
  } catch (e) {
    // 静默重试，避免频繁打断
  }
}

function stopCamera() {
  if (timer) { clearInterval(timer); timer = null }
  if (stream) { stream.getTracks().forEach((t) => t.stop()); stream = null }
  streaming.value = false
  overlayUrl.value = ''
  liveItems.value = []
}

function capture() {
  const video = videoRef.value
  if (!video) return
  const canvas = document.createElement('canvas')
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
  canvas.getContext('2d').drawImage(video, 0, 0)
  const a = document.createElement('a')
  a.href = canvas.toDataURL('image/jpeg')
  a.download = `camera_${Date.now()}.jpg`
  a.click()
  ElMessage.success('截图已保存')
}

onBeforeUnmount(stopCamera)
</script>

<style scoped lang="scss">
.cam-card { max-width: 860px; margin: 0 auto; }
.cam-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.section-title { margin: 0; font-size: 16px; }
.title-row { display: flex; align-items: center; gap: 10px; }
.stage { position: relative; border-radius: 12px; overflow: hidden; background: #0F172A; aspect-ratio: 4 / 3; }
video, .overlay { width: 100%; height: 100%; object-fit: contain; }
.overlay { position: absolute; inset: 0; }
.stage-tip { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #94A3B8; gap: 12px; }
.live-items { margin-top: 16px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.muted { color: var(--text-sub); }
</style>
