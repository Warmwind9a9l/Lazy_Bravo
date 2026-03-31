<template>
  <div class="skeleton-task">
    <div class="skeleton skeleton-checkbox" />
    <div class="skeleton skeleton-text" />
  </div>
</template>

<script setup lang="ts">
/**
 * 任务项骨架屏
 */
</script>

<style scoped>
.skeleton-task {
  @apply flex items-center gap-3 p-3;
}
.skeleton {
  @apply bg-gray-200 rounded animate-pulse;
}
.skeleton-checkbox {
  @apply w-4 h-4 rounded;
}
.skeleton-text {
  @apply flex-1 h-4 rounded;
}
</style>