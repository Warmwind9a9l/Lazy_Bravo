<template>
  <div class="board-page">
    <!-- 头部 -->
    <header class="board-header">
      <div>
        <h1 class="page-title">项目看板</h1>
        <p class="page-subtitle">Creative Workflow Manager</p>
      </div>
      <div class="header-actions">
        <router-link to="/settings" class="settings-btn">
          <i class="fas fa-cog" />
        </router-link>
        <ViewTabs v-model="currentView" :counts="viewCounts" />
      </div>
    </header>

    <!-- 新建项目 -->
    <div class="new-project-card glass-card">
      <ProjectForm @create="createProject">
        <template #tag-selector>
          <TagSelector
            :tags="tagStore.tags"
            :selected-ids="selectedTagIds"
            @toggle="toggleTag"
            @add="addTag"
            @delete="deleteTag"
          />
        </template>
      </ProjectForm>
    </div>

    <!-- 加载状态 -->
    <div v-if="projectStore.loading" class="skeleton-grid">
      <ProjectSkeleton v-for="i in 3" :key="i" />
    </div>

    <!-- 空状态 -->
    <EmptyState
      v-else-if="filteredProjects.length === 0"
      icon="📋"
      title="暂无项目"
      :description="emptyDescription"
    >
      <Button variant="primary" @click="focusNewProject">创建第一个项目</Button>
    </EmptyState>

    <!-- 项目列表 -->
    <TransitionGroup v-else name="list" tag="div" class="project-list">
      <ProjectRow
        v-for="project in filteredProjects"
        :key="project.id"
        :project="project"
        @open-folder="openFolder"
        @delete="deleteProject"
        @toggle-task="toggleTask"
      />
    </TransitionGroup>

    <ConfirmDialog />
  </div>
</template>

<script setup lang="ts">
/**
 * 项目看板页面 - 玻璃态设计
 */
import { ref, computed, onMounted } from 'vue';
import { useTagStore, useProjectStore, useUIStore } from '@/stores';
import { taskApi } from '@/api';
import { useKeyboard } from '@/composables/useKeyboard';
import type { ViewType } from '@/types';

import ViewTabs from '@/components/ViewTabs.vue';
import ProjectForm from '@/components/ProjectForm.vue';
import TagSelector from '@/components/TagSelector.vue';
import ProjectRow from '@/components/ProjectRow.vue';
import EmptyState from '@/components/EmptyState.vue';
import Button from '@/components/common/Button.vue';
import ConfirmDialog from '@/components/common/ConfirmDialog.vue';
import { ProjectSkeleton } from '@/components/skeleton';

// Stores
const tagStore = useTagStore();
const projectStore = useProjectStore();
const uiStore = useUIStore();

// State
const currentView = ref<ViewType>('recent');
const selectedTagIds = ref(new Set<number>());

// Computed
const viewCounts = computed(() => ({
  recent: projectStore.projects.filter(p => p.status === 0).length,
  all: projectStore.projects.length,
  finished: projectStore.projects.filter(p => p.status === 1).length
}));

const filteredProjects = computed(() => {
  const { projects } = projectStore;
  if (currentView.value === 'all') return projects;
  if (currentView.value === 'finished') return projects.filter(p => p.status === 1);
  return projects.filter(p => p.status === 0);
});

const emptyDescription = computed(() => {
  if (currentView.value === 'finished') return '还没有完成的项目';
  if (currentView.value === 'all') return '创建一个新项目开始工作';
  return '创建一个新项目开始创作吧';
});

// Methods
const focusNewProject = () => {
  const input = document.querySelector('input[placeholder="项目主标题..."]') as HTMLInputElement;
  input?.focus();
};

const toggleTag = (id: number) => {
  selectedTagIds.value.has(id) ? selectedTagIds.value.delete(id) : selectedTagIds.value.add(id);
};

const createProject = async (data: { type: 'video' | 'photo'; mainTitle: string; subTitle: string }) => {
  await projectStore.createProject({
    template: data.type,
    main_title: data.mainTitle,
    sub_title: data.subTitle,
    tag_ids: Array.from(selectedTagIds.value)
  });
  selectedTagIds.value = new Set();
};

const addTag = (name: string) => tagStore.createTag(name);

const deleteTag = (id: number, name: string) => {
  uiStore.showConfirm('删除标签', `确定删除 #${name}？\n关联此标签的项目将自动解除关联。`, () => {
    tagStore.deleteTag(id);
    selectedTagIds.value.delete(id);
  });
};

const openFolder = (id: string) => projectStore.openProjectFolder(id);

const deleteProject = (id: string, title: string) => {
  uiStore.showConfirm('删除项目', `确定删除【${title}】？\n此操作将删除数据库记录和本地文件夹！`, () => {
    projectStore.deleteProject(id);
  });
};

const toggleTask = async (taskId: number, checked: boolean) => {
  const project = projectStore.projects.find(p => p.tasks.some(t => t.id === taskId));
  if (!project) return;

  const result = await taskApi.updateTask({ id: taskId, completed: checked ? 1 : 0 });
  if (result.status === 'success') {
    projectStore.updateProjectStatus(project.id, result.project_status ?? project.status);
    const task = project.tasks.find(t => t.id === taskId);
    if (task) task.is_completed = checked ? 1 : 0;
  }
};

// Keyboard shortcuts
const { onKey } = useKeyboard();
onKey('ctrl+n', () => focusNewProject());

// Lifecycle
onMounted(async () => {
  await projectStore.refreshProjects();
  await tagStore.loadTags();
});
</script>

<style scoped>
.board-page {
  @apply max-w-5xl mx-auto p-6 md:p-10 min-h-screen;
}
.board-header {
  @apply mb-10 flex flex-col md:flex-row justify-between items-start md:items-end gap-6;
}
.page-title {
  @apply text-3xl font-bold;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.page-subtitle {
  @apply text-sm text-gray-400 mt-1 font-medium;
}
.header-actions {
  @apply flex items-center gap-4;
}
.settings-btn {
  @apply w-10 h-10 flex items-center justify-center rounded-xl transition-all duration-300;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #6b7280;
}
.settings-btn:hover {
  background: rgba(30, 58, 95, 0.08);
  border-color: rgba(30, 58, 95, 0.2);
  color: #1e3a5f;
}
.new-project-card {
  @apply mb-8 p-6;
}
.skeleton-grid {
  @apply gap-4;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
}
.project-list {
  @apply space-y-4;
}
</style>