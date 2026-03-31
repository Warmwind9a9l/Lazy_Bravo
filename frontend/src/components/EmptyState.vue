<template>
  <div class="empty-state">
    <div class="empty-icon">{{ icon }}</div>
    <h3 class="empty-title">{{ title }}</h3>
    <p class="empty-desc">{{ description }}</p>
    <div v-if="$slots.default" class="empty-action">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 空状态组件 - 无数据时显示
 */
withDefaults(defineProps<{
  icon?: string;
  title: string;
  description?: string;
}>(), {
  icon: '📋',
  description: ''
});
</script>

<style scoped>
.empty-state {
  @apply flex flex-col items-center justify-center py-16 text-center;
}
.empty-icon {
  @apply text-6xl mb-4 opacity-50;
}
.empty-title {
  @apply text-lg font-bold text-gray-700 mb-2;
}
.empty-desc {
  @apply text-sm text-gray-400 mb-6;
}
.empty-action {
  @apply flex gap-3;
}
</style>