<template>
  <div class="err-page">
    <el-result icon="info" title="404 页面不存在" sub-title="您访问的页面已被移动或删除">
      <template #extra>
        <el-button type="primary" @click="$router.push('/dashboard')">返回首页</el-button>
      </template>
    </el-result>
  </div>
</template>
<style scoped>
.err-page { height: 100%; display: flex; align-items: center; justify-content: center; }
</style>
