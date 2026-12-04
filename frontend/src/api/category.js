import request from './request'

export const listCategories = () => request.get('/categories')
