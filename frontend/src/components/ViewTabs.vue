<template>
  <div class="view-tabs glass">
    <button
      v-for="tab in tabs"
      :key="tab.value"
      :class="['tab-item', { active: modelValue === tab.value }]"
      @click="$emit('update:modelValue', tab.value)"
    >
      <span class="tab-label">{{ tab.label }}</span>
      <span v-if="getCount(tab.value) !== undefined" class="tab-badge">
        {{ getCount(tab.value) }}
      </span>
    </button>
  </div>
</template>

<script setup lang="ts">
/**
 * 视图切换标签 - 玻璃态设计
 */
import type { ViewType } from '@/types';

const props = withDefaults(defineProps<{
  modelValue: ViewType;
  counts?: Partial<Record<ViewType, number>>;
}>(), {
  counts: () => ({})
});

defineEmits<{
  'update:modelValue': [view: ViewType];
}>();

const tabs: { label: string; value: ViewType }[] = [
  { label: '进行中', value: 'recent' },
  { label: '全部', value: 'all' },
  { label: '已完成', value: 'finished' }
];

const getCount = (view: ViewType) => props.counts?.[view];
</script>

<style scoped>
.view-tabs {
  @apply flex gap-1 p-1.5 rounded-2xl;
}
.tab-item {
  @apply flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-300;
}
.tab-item:not(.active) {
  @apply text-gray-500;
}
.tab-item:not(.active):hover {
  background: rgba(30, 58, 95, 0.06);
  color: #1e3a5f;
}
.tab-item.active {
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(30, 58, 95, 0.25);
}
.tab-badge {
  @apply min-w-[22px] h-5 px-1.5 rounded-full text-[10px] font-bold
    flex items-center justify-center transition-all duration-300;
}
.tab-item:not(.active) .tab-badge {
  background: rgba(30, 58, 95, 0.08);
  color: #1e3a5f;
}
.tab-item.active .tab-badge {
  background: rgba(255, 255, 255, 0.25);
  color: white;
}
</style>