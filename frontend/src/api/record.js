import request from './request'

export const listRecords = (params) => request.get('/records', { params })
export const getRecord = (id) => request.get(`/records/${id}`)
export const deleteRecord = (id) => request.delete(`/records/${id}`)
