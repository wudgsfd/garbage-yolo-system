import request from './request'

export const getOverview = () => request.get('/stats/overview')
export const getCategoryPie = () => request.get('/stats/category-pie')
export const getTrend = (days = 30) => request.get('/stats/trend', { params: { days } })
export const getTopItems = () => request.get('/stats/top-items')
export const getConfidenceBuckets = () => request.get('/stats/confidence-buckets')
export const getSourcePie = () => request.get('/stats/source-pie')
export const getTrendByCategory = (days = 30) => request.get('/stats/trend-by-category', { params: { days } })
export const getRecentRecords = () => request.get('/stats/recent')
export const getUserRank = () => request.get('/stats/user-rank')
