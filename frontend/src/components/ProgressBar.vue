<template>
  <div class="progress-bar">
    <div class="progress-track">
      <div class="progress-fill" :style="{ width: percent + '%' }" />
    </div>
    <span class="progress-text">{{ completed }}/{{ total }} 完成</span>
  </div>
</template>

<script setup lang="ts">
/**
 * 任务进度条组件
 */
import { computed } from 'vue';

const props = defineProps<{
  completed: number;
  total: number;
}>();

const percent = computed(() => {
  if (props.total === 0) return 0;
  return Math.round((props.completed / props.total) * 100);
});
</script>

<style scoped>
.progress-bar {
  @apply flex items-center gap-3;
}
.progress-track {
  @apply flex-1 h-2 bg-gray-200 rounded-full overflow-hidden;
}
.progress-fill {
  @apply h-full bg-gradient-to-r from-blue-500 to-blue-400 transition-all duration-500;
}
.progress-text {
  @apply text-xs text-gray-500 font-medium whitespace-nowrap;
}
</style>