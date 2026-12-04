<template>
  <el-tag :color="bg" effect="dark" round class="cat-tag">{{ name || code }}</el-tag>
</template>

<script setup>
import { computed } from 'vue'
import { useDictStore } from '@/stores/dict'

const props = defineProps({
  code: { type: String, default: '' },
  name: { type: String, default: '' }
})
const dict = useDictStore()

const meta = computed(() => dict.getCategory(props.code))
const bg = computed(() => meta.value.color || '#6B7280')
</script>

<style scoped>
.cat-tag { border: none; }
</style>
