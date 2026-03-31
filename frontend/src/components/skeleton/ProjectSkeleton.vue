<template>
  <div class="skeleton-card">
    <div class="skeleton skeleton-w-24 skeleton-h-4" />
    <div class="skeleton skeleton-w-40 skeleton-h-6 mt-2" />
    <div class="flex gap-2 mt-3">
      <div class="skeleton skeleton-w-16 skeleton-h-5" />
      <div class="skeleton skeleton-w-12 skeleton-h-5" />
    </div>
    <div class="flex gap-2 mt-4">
      <div class="skeleton skeleton-w-20 skeleton-h-8" />
      <div class="skeleton skeleton-w-20 skeleton-h-8" />
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 项目卡片骨架屏
 */
</script>

<style scoped>
.skeleton-card {
  @apply bg-white rounded-lg border p-5;
}
.skeleton {
  @apply bg-gray-200 rounded animate-pulse;
}
.skeleton-w-24 { width: 6rem; }
.skeleton-w-40 { width: 10rem; }
.skeleton-w-16 { width: 4rem; }
.skeleton-w-12 { width: 3rem; }
.skeleton-w-20 { width: 5rem; }
.skeleton-h-4 { height: 1rem; }
.skeleton-h-5 { height: 1.25rem; }
.skeleton-h-6 { height: 1.5rem; }
.skeleton-h-8 { height: 2rem; }
</style>