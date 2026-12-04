<template>
  <div class="err-page">
    <el-result icon="warning" title="403 无权限" sub-title="当前账号无权访问该页面">
      <template #extra>
        <el-button type="primary" @click="$router.push('/dashboard')">返回看板</el-button>
      </template>
    </el-result>
  </div>
</template>
<style scoped>
.err-page { height: 100%; display: flex; align-items: center; justify-content: center; }
</style>
