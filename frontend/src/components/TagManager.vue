<template>
  <div class="px-6 py-6 border-t bg-gray-50/80">
    <h3 class="text-[11px] font-black text-gray-500 uppercase tracking-widest mb-4">项目标签</h3>

    <!-- 已有标签 -->
    <div class="flex flex-wrap gap-2.5 min-h-[32px]">
      <span v-for="tag in projectTags" :key="tag.id" class="project-tag">
        <span class="opacity-40 text-[9px]">#</span>{{ tag.name }}
      </span>
    </div>

    <!-- 标签管理 -->
    <div class="relative mt-5">
      <Button variant="tag" @click="showPanel = !showPanel">
        <i class="fas fa-tags" /> 管理所有标签
      </Button>

      <div v-if="showPanel" class="tag-panel">
        <p class="text-[10px] text-gray-400 mb-3 uppercase font-bold">点击标签进行快速增减</p>
        <div class="flex flex-wrap gap-2 max-h-60 overflow-y-auto">
          <button
            v-for="tag in allTags"
            :key="tag.id"
            :class="tagButtonClass(tag.id)"
            @click="$emit('toggle', tag.id, projectTagIds.has(tag.id))"
          >
            {{ tag.name }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 项目标签管理组件
 */
import { ref, computed } from 'vue';
import type { Tag } from '@/types';
import Button from './common/Button.vue';

const props = defineProps<{
  projectTags: Tag[];
  allTags: Tag[];
  projectTagIds: Set<number>;
}>();

defineEmits<{ toggle: [tagId: number, isActive: boolean] }>();

const showPanel = ref(false);

const tagButtonClass = (tagId: number) => computed(() => [
  'text-[11px] px-3 py-2 rounded-xl transition-all',
  props.projectTagIds.has(tagId)
    ? 'bg-blue-600 text-white shadow-md scale-105'
    : 'bg-gray-50 text-gray-400 border hover:bg-white hover:text-blue-500'
]).value;
</script>

<style scoped>
.project-tag {
  @apply px-3 py-1.5 rounded-lg text-[11px] font-bold bg-gradient-to-br from-blue-50 to-blue-100/50 text-blue-600 border border-blue-200/60 shadow-sm;
}
.tag-panel {
  @apply absolute bottom-full mb-2 left-0 w-64 bg-white border shadow-2xl rounded-2xl p-4 z-50;
}
</style>