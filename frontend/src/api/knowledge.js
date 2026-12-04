import request from './request'

export const listArticles = (params) => request.get('/knowledge', { params })
export const getArticle = (id) => request.get(`/knowledge/${id}`)
