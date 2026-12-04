import request from './request'

// 用户管理
export const listUsers = (params) => request.get('/admin/users', { params })
export const setUserStatus = (id, status) => request.put(`/admin/users/${id}/status`, { status })
export const setUserRole = (id, role) => request.put(`/admin/users/${id}/role`, { role })

// 全局记录
export const listAllRecords = (params) => request.get('/admin/records', { params })
export const deleteAdminRecord = (id) => request.delete(`/admin/records/${id}`)

// 知识文章管理
export const listArticles = (params) => request.get('/admin/articles', { params })
export const createArticle = (data) => request.post('/admin/articles', data)
export const updateArticle = (id, data) => request.put(`/admin/articles/${id}`, data)
export const setArticleStatus = (id, status) => request.put(`/admin/articles/${id}/status`, { status })
export const deleteArticle = (id) => request.delete(`/admin/articles/${id}`)
