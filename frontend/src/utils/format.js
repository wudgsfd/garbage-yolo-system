import dayjs from 'dayjs'

// 置信度 0~1 → 百分比字符串
export function formatConfidence(v) {
  if (v === null || v === undefined) return '--'
  return `${(Number(v) * 100).toFixed(1)}%`
}

// 时间格式化
export function formatTime(t) {
  return t ? dayjs(t).format('YYYY-MM-DD HH:mm:ss') : '--'
}

// 占位图（记录无真实图片时兜底）
export const PLACEHOLDER =
  'data:image/svg+xml;charset=UTF-8,' +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" width="320" height="240"><rect width="100%" height="100%" fill="#EEF2F7"/><text x="50%" y="50%" fill="#9CA3AF" font-size="16" text-anchor="middle" dominant-baseline="middle">暂无图片</text></svg>`
  )

// 图片地址兜底：缺失时返回占位图
export function imgUrl(url) {
  return url || PLACEHOLDER
}

// 来源文案
export function sourceText(src) {
  return src === 'camera' ? '摄像头' : '本地上传'
}

// 检测引擎推理模式映射（onnx / pt / 本地）
export const ENGINE_MODE_MAP = {
  onnx: { label: 'ONNX 推理', type: 'success' },
  pt: { label: 'PyTorch 推理', type: 'primary' },
  mock: { label: '本地推理', type: 'info' },
}

export function engineMode(mode) {
  return ENGINE_MODE_MAP[mode] || { label: '未知模式', type: 'info' }
}
