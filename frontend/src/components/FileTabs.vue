<template>
  <div class="flex items-center gap-2 overflow-x-auto py-2">
    <button
      v-for="file in files"
      :key="file.id"
      :class="tabClass(file.id)"
      @click="$emit('switch', file)"
    >
      <i class="far fa-file-alt opacity-50" />
      <span class="max-w-[120px] truncate">{{ file.file_name }}</span>
    </button>
    <span v-if="files.length === 0" class="text-xs text-gray-400 italic">暂无可选文本文件</span>
  </div>
</template>

<script setup lang="ts">
/**
 * 文件标签页组件
 */
import { computed } from 'vue';
import type { TxtFile } from '@/types';

const props = defineProps<{
  files: TxtFile[];
  currentId: string;
}>();

defineEmits<{ switch: [file: TxtFile] }>();

const tabClass = (fileId: string) => computed(() => [
  'flex items-center gap-2 px-4 py-2 text-xs font-bold rounded-xl transition whitespace-nowrap',
  props.currentId === fileId
    ? 'bg-blue-600 text-white shadow-md'
    : 'bg-gray-50 text-gray-500 hover:bg-gray-200'
]).value;
</script>