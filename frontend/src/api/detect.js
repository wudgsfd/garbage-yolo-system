import request from './request'

// 上传图片识别（multipart）
export const detectImage = (file) => {
  const form = new FormData()
  form.append('file', file)
  return request.post('/detect/image', form, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 摄像头逐帧识别（base64）
export const detectFrame = (imageBase64, source = 'camera') =>
  request.post('/detect/frame', { imageBase64, source })

// 检测引擎与推理模式状态
export const getEngine = () => request.get('/detect/engine')

// 全部预置模型与当前激活模型
export const getModels = () => request.get('/detect/models')

// 全局切换检测模型
export const switchModel = (key) => request.post('/detect/models/switch', { key })
