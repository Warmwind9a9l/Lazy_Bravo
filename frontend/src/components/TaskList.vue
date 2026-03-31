<template>
  <div class="flex-1 overflow-y-auto p-4 space-y-2">
    <div
      v-for="task in tasks"
      :key="task.id"
      class="flex items-center p-3 rounded-xl hover:bg-gray-100 transition cursor-pointer"
    >
      <input
        type="checkbox"
        :checked="task.is_completed === 1"
        class="w-4 h-4 rounded border-gray-300 text-blue-600 focus:ring-0"
        @change="$emit('toggle', task.id, ($event.target as HTMLInputElement).checked)"
      >
      <span :class="['ml-3 text-sm text-gray-600', { 'line-through opacity-50': task.is_completed === 1 }]">
        {{ task.task_name }}
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 任务列表组件
 */
import type { Task } from '@/types';

defineProps<{ tasks: Task[] }>();
defineEmits<{
  toggle: [taskId: number, checked: boolean];
}>();
</script>