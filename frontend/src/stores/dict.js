import { defineStore } from 'pinia'
import { listCategories } from '@/api/category'

export const useDictStore = defineStore('dict', {
  state: () => ({
    categories: [],
    loaded: false
  }),

  getters: {
    byCode: (s) => Object.fromEntries(s.categories.map((c) => [c.code, c]))
  },

  actions: {
    async fetchCategories(force = false) {
      if (this.loaded && !force) return this.categories
      this.categories = await listCategories()
      this.loaded = true
      return this.categories
    },

    getCategory(code) {
      return this.byCode[code] || {}
    }
  }
})
