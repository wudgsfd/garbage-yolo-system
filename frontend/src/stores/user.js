import { defineStore } from 'pinia'
import { login as loginApi, getProfile } from '@/api/auth'

const TOKEN_KEY = 'gy_token'
const USER_KEY = 'gy_user'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    info: JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  }),

  getters: {
    isLoggedIn: (s) => !!s.token,
    isAdmin: (s) => s.info?.role === 'admin',
    nickname: (s) => s.info?.nickname || s.info?.username || ''
  },

  actions: {
    async login(form) {
      const data = await loginApi(form)
      this.token = data.accessToken
      this.info = data.user
      localStorage.setItem(TOKEN_KEY, this.token)
      localStorage.setItem(USER_KEY, JSON.stringify(this.info))
      return data.user
    },

    async refreshProfile() {
      const info = await getProfile()
      this.info = info
      localStorage.setItem(USER_KEY, JSON.stringify(info))
      return info
    },

    setInfo(info) {
      this.info = info
      localStorage.setItem(USER_KEY, JSON.stringify(info))
    },

    logout() {
      this.token = ''
      this.info = null
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
    }
  }
})
