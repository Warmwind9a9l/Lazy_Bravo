<template>
  <div class="border-t pt-3">
    <div class="flex items-center justify-between mb-2">
      <span class="text-[10px] font-bold text-gray-400 uppercase tracking-widest">选择标签 (点击切换)</span>
      <div class="flex gap-2">
        <input
          v-model="newTagName"
          type="text"
          placeholder="新标签名..."
          class="text-xs border rounded-md px-2 py-1 outline-none focus:border-blue-400"
          @keyup.enter="addTag"
        >
        <Button variant="secondary" @click="addTag">+ 存入池</Button>
      </div>
    </div>

    <!-- 标签池 -->
    <div class="flex flex-wrap gap-2">
      <div v-for="tag in tags" :key="tag.id" class="relative group">
        <span :class="tagClass(tag.id)" @click="emit('toggle', tag.id)">
          #{{ tag.name }}
        </span>
        <button
          class="absolute -right-1 -top-1 bg-red-500 text-white w-4 h-4 rounded-full text-[10px] opacity-0 group-hover:opacity-100 transition"
          @click.stop="emit('delete', tag.id, tag.name)"
        >×</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 标签选择器 - 用于新建项目时选择标签
 */
import { ref } from 'vue';
import type { Tag } from '@/types';
import Button from './common/Button.vue';

const props = defineProps<{
  tags: Tag[];
  selectedIds: Set<number>;
}>();

const emit = defineEmits<{
  toggle: [tagId: number];
  add: [name: string];
  delete: [id: number, name: string];
}>();

const newTagName = ref('');

const addTag = () => {
  if (newTagName.value.trim()) {
    emit('add', newTagName.value.trim());
    newTagName.value = '';
  }
};

const tagClass = (tagId: number) => [
  'cursor-pointer px-3 py-1 rounded text-xs font-medium transition-all',
  props.selectedIds.has(tagId)
    ? 'bg-blue-600 text-white shadow-md scale-105'
    : 'bg-gray-50 text-gray-400 border hover:bg-white hover:text-blue-500'
];
</script>