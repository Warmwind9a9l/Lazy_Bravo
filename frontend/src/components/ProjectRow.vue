<template>
  <div :class="rowClass">
    <!-- 左侧信息 -->
    <div class="project-info">
      <!-- 日期 -->
      <div class="project-date">
        <i class="far fa-calendar-alt" />
        {{ project.display_date }}
      </div>

      <!-- 标题 -->
      <div class="project-title">
        <router-link :to="`/project/${project.id}`" class="title-link group">
          <span class="main-title">{{ project.main_title }}</span>
          <span v-if="project.sub_title" class="sub-title">{{ project.sub_title }}</span>
        </router-link>

        <!-- 类型标签 -->
        <span class="type-tag">{{ project.type }}</span>

        <!-- 完成状态 -->
        <span v-if="project.status === 1" class="done-tag">✓ DONE</span>
      </div>

      <!-- 标签 -->
      <div class="project-tags">
        <span v-for="name in project.tags" :key="name" class="tag">#{{ name }}</span>
      </div>

      <!-- 操作按钮 -->
      <div class="project-actions">
        <button class="action-btn" @click="$emit('open-folder', project.id)">
          📂 打开目录
        </button>
        <button class="action-btn delete" @click="$emit('delete', project.id, project.main_title)">
          🗑️ 删除
        </button>
      </div>
    </div>

    <!-- 右侧任务 -->
    <div class="project-tasks">
      <label v-for="task in project.tasks" :key="task.id" class="task-item">
        <input
          type="checkbox"
          class="hidden"
          :checked="task.is_completed === 1"
          @change="$emit('toggle-task', task.id, ($event.target as HTMLInputElement).checked)"
        >
        <span :class="['task-text', { completed: task.is_completed === 1 }]">
          {{ task.task_name }}
        </span>
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 项目行组件 - 玻璃态设计
 */
import { computed } from 'vue';
import type { Project } from '@/types';

const props = defineProps<{ project: Project }>();

defineEmits<{
  'open-folder': [id: string];
  'delete': [id: string, title: string];
  'toggle-task': [taskId: number, checked: boolean];
}>();

const rowClass = computed(() => [
  'project-row',
  props.project.status === 1 ? 'is-done' : 'is-active'
]);
</script>

<style scoped>
.project-row {
  @apply flex flex-col md:flex-row md:items-center justify-between gap-6 transition-all duration-300;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 20px;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(31, 38, 135, 0.08);
}
.project-row:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 48px rgba(31, 38, 135, 0.12);
  border-color: rgba(102, 126, 234, 0.3);
}

/* 状态边框 */
.project-row.is-active {
  border-left: 4px solid;
  border-image: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%) 1;
}
.project-row.is-done {
  border-left: 4px solid;
  border-image: linear-gradient(135deg, #059669 0%, #10b981 100%) 1;
}

/* 子元素样式 */
.project-info {
  @apply min-w-[280px];
}
.project-date {
  @apply flex items-center gap-2 text-sm text-gray-400 mb-2 font-medium;
}
.project-title {
  @apply flex items-baseline gap-3 flex-wrap;
}
.title-link {
  @apply cursor-pointer;
}
.main-title {
  @apply font-bold text-gray-800 text-lg transition-all duration-300;
}
.title-link:hover .main-title {
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.sub-title {
  @apply text-gray-500 text-base;
}
.type-tag {
  @apply px-2.5 py-1 rounded-lg text-[10px] text-gray-500 font-semibold uppercase tracking-wide;
  background: rgba(30, 58, 95, 0.06);
}
.done-tag {
  @apply text-[10px] px-2.5 py-1 rounded-lg font-bold uppercase;
  background: linear-gradient(135deg, #059669 0%, #10b981 100%);
  color: white;
}

.project-tags {
  @apply flex flex-wrap gap-2 mt-2;
}
.project-tags .tag {
  @apply text-[10px] px-2.5 py-1 rounded-lg font-medium;
  background: rgba(30, 58, 95, 0.06);
  color: #1e3a5f;
}

.project-actions {
  @apply flex items-center gap-4 mt-3 text-xs;
}
.action-btn {
  @apply text-gray-400 font-medium transition-all duration-300 px-3 py-1.5 rounded-lg;
  background: rgba(255, 255, 255, 0.5);
}
.action-btn:hover {
  background: rgba(30, 58, 95, 0.08);
  color: #1e3a5f;
}
.action-btn.delete:hover {
  background: rgba(220, 38, 38, 0.08);
  color: #dc2626;
}

/* 任务样式 */
.project-tasks {
  @apply flex flex-wrap gap-2 md:justify-end;
}
.task-item {
  @apply cursor-pointer;
}
.task-text {
  @apply inline-flex items-center px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-300;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #6b7280;
}
.task-text:hover {
  background: rgba(30, 58, 95, 0.06);
  border-color: rgba(30, 58, 95, 0.2);
  color: #1e3a5f;
}
.task-text.completed {
  background: linear-gradient(135deg, #059669 0%, #10b981 100%);
  border-color: transparent;
  color: white;
  box-shadow: 0 4px 15px rgba(16, 185, 129, 0.2);
}
</style>