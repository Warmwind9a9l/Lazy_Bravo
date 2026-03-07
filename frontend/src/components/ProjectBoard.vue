<template>
  <div class="max-w-5xl mx-auto p-4 md:p-8 bg-gray-50 min-h-screen">
    <!-- 头部标题 -->
    <header class="mb-8 flex flex-col md:flex-row justify-between items-end gap-4">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">项目看板</h1>
        <p class="text-sm text-gray-400 mt-1">Creative Workflow Manager</p>
      </div>
      <nav class="flex border-b w-full md:w-auto">
        <button
          @click="switchTab('recent')"
          :class="[tabBtnClass, currentView === 'recent' ? 'tab-active' : 'tab-inactive']"
        >
          进行中
        </button>
        <button
          @click="switchTab('all')"
          :class="[tabBtnClass, currentView === 'all' ? 'tab-active' : 'tab-inactive']"
        >
          全部
        </button>
        <button
          @click="switchTab('finished')"
          :class="[tabBtnClass, currentView === 'finished' ? 'tab-active' : 'tab-inactive']"
        >
          已完成
        </button>
      </nav>
    </header>

    <!-- 新建项目卡片 -->
    <div class="card mb-6">
      <div class="flex flex-wrap gap-3 mb-4">
        <input
          v-model="newProject.main_title"
          type="text"
          placeholder="项目主标题..."
          class="input-base min-w-[200px]"
        >
        <input
          v-model="newProject.sub_title"
          type="text"
          placeholder="项目副标题..."
          class="input-base min-w-[150px]"
        >
        <div class="flex gap-2 w-full md:w-auto">
          <button @click="addProject('video')" class="btn-primary">
            + 视频
          </button>
          <button @click="addProject('photo')" class="btn-primary-alt">
            + 照片
          </button>
        </div>
      </div>

      <!-- 标签选择区 -->
      <div class="border-t pt-3">
        <div class="flex items-center justify-between mb-2">
          <span class="text-[10px] font-bold text-gray-400 uppercase tracking-widest">选择标签 (点击切换)</span>
          <div class="flex gap-2">
            <input
              v-model="newTagName"
              type="text"
              placeholder="新标签名..."
              class="input-sm"
            >
            <button @click="addNewTagToPool" class="btn-secondary">
              + 存入池
            </button>
          </div>
        </div>
        <div id="tag-pool" class="flex flex-wrap gap-2">
          <div
            v-for="tag in tags"
            :key="tag.id"
            class="relative flex items-center group"
          >
            <span
              :class="['tag-pill', getTagClass(tag.id)]"
              @click="toggleTagSelection(tag.id)"
            >
              #{{ tag.name }}
            </span>
            <button
              @click.stop="deleteTagFromPool(tag.id, tag.name)"
              class="delete-tag-btn"
            >
              ×
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 项目列表 -->
    <div id="project-list" class="space-y-3">
      <div
        v-for="p in filteredProjects"
        :key="p.id"
        :class="['project-row', p.status === 1 ? 'row-done' : 'row-active']"
        :data-status="p.status || 0"
      >
        <div class="min-w-[260px]">
          <!-- 日期 -->
          <div class="flex items-center gap-1 text-[14px] text-gray-400 mb-1 font-mono">
            <i class="far fa-calendar-alt"></i>
            {{ p.display_date }}
          </div>

          <!-- 标题和类型 -->
          <div class="flex items-baseline gap-3 flex-wrap">
            <router-link
              :to="`/project/${p.id}`"
              class="group hover:text-blue-600 transition-colors"
            >
              <span class="font-bold text-gray-800 group-hover:text-blue-600 text-lg">
                {{ p.main_title }}
              </span>

              <span v-if="p.sub_title" class="text-gray-500 font-medium text-base ml-1">
                {{ p.sub_title }}
              </span>
            </router-link>

            <span class="type-badge">
              {{ p.type }}
            </span>

            <span v-if="p.status === 1" class="finish-badge">
              DONE
            </span>
          </div>

          <!-- 项目标签 -->
          <div class="flex flex-wrap gap-1 mt-1">
            <span
              v-for="t_name in p.tags"
              :key="t_name"
              class="tag-project"
            >
              #{{ t_name }}
            </span>
          </div>

          <!-- 操作按钮 -->
          <div class="flex items-center gap-4 mt-2 text-xs text-gray-400">
            <button
              @click="openFolder(p.id)"
              class="hover:text-blue-500 flex items-center gap-1"
              :data-id="p.id"
            >
              📂 <span class="underline">打开目录</span>
            </button>
            <button
              @click="deleteProject(p.id, p.main_title)"
              class="hover:text-red-500 text-gray-400 flex items-center gap-1"
              :data-id="p.id"
              :data-title="p.main_title"
            >
              🗑️ <span class="underline">删除项目</span>
            </button>
          </div>
        </div>

        <!-- 任务复选框 -->
        <div class="flex flex-wrap gap-2 md:justify-end">
          <label
            v-for="t in p.tasks"
            :key="t.id"
            class="flex items-center gap-1"
          >
            <input
              type="checkbox"
              :data-task-id="t.id"
              class="task-input"
              :checked="t.is_completed === 1"
              @change="handleToggle($event, t.id, p)"
            >
            <span class="task-label">{{ t.task_name }}</span>
          </label>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue';
import { projectApi, tagApi, taskApi } from '../api';

export default {
  name: 'ProjectBoard',
  setup() {
    const projects = ref([]);
    const tags = ref([]);
    const currentView = ref('recent');
    const selectedTagIds = ref(new Set());
    const newProject = ref({ main_title: '', sub_title: '' });
    const newTagName = ref('');

    // Tab 按钮基础类
    const tabBtnClass = 'px-4 py-2 text-sm';

    // 加载项目数据
    const loadProjects = async () => {
      try {
        const data = await projectApi.getAllProjects();
        projects.value = data;
      } catch (error) {
        console.error('加载项目失败:', error);
      }
    };

    // 加载标签数据
    const loadTags = async () => {
      try {
        const data = await tagApi.getAllTags();
        tags.value = data;
      } catch (error) {
        console.error('加载标签失败:', error);
      }
    };

    // 获取标签样式类
    const getTagClass = (tagId) => {
      return selectedTagIds.value.has(tagId) ? 'tag-pill-selected' : 'tag-pill-unselected';
    };

    // 过滤项目
    const filteredProjects = computed(() => {
      return projects.value.filter(p => {
        if (currentView.value === 'all') return true;
        if (currentView.value === 'finished') return p.status === 1;
        if (currentView.value === 'recent') return p.status === 0;
        return true;
      });
    });

    // 切换标签
    const switchTab = (view) => {
      currentView.value = view;
    };

    // 切换标签选择
    const toggleTagSelection = (tagId) => {
      if (selectedTagIds.value.has(tagId)) {
        selectedTagIds.value.delete(tagId);
      } else {
        selectedTagIds.value.add(tagId);
      }
    };

    // 添加新项目
    const addProject = async (type) => {
      if (!newProject.value.main_title) {
        alert('请输入项目主标题');
        return;
      }

      try {
        const result = await projectApi.createProject({
          template: type,
          main_title: newProject.value.main_title,
          sub_title: newProject.value.sub_title,
          tag_ids: Array.from(selectedTagIds.value)
        });

        if (result.status === 'success') {
          await loadProjects();
          newProject.value = { main_title: '', sub_title: '' };
          selectedTagIds.value = new Set();
        }
      } catch (error) {
        console.error('创建项目失败:', error);
      }
    };

    // 添加新标签
    const addNewTagToPool = async () => {
      if (!newTagName.value.trim()) return;

      try {
        await tagApi.createTag(newTagName.value.trim());
        newTagName.value = '';
        await loadTags();
      } catch (error) {
        console.error('创建标签失败:', error);
      }
    };

    // 删除标签
    const deleteTagFromPool = async (tagId, tagName) => {
      if (!confirm(`确定要从标签池中永久删除 [#${tagName}] 吗？\n已关联此标签的项目将自动解除关联。`)) {
        return;
      }

      try {
        await tagApi.deleteTag(tagId);
        selectedTagIds.value.delete(tagId);
        await loadTags();
      } catch (error) {
        console.error('删除标签失败:', error);
      }
    };

    // 处理任务状态切换
    const handleToggle = async (event, taskId, project) => {
      try {
        const result = await taskApi.updateTask({
          id: taskId,
          completed: event.target.checked ? 1 : 0
        });

        if (result.status === 'success') {
          project.status = result.project_status;
          const task = project.tasks.find(t => t.id === taskId);
          if (task) {
            task.is_completed = event.target.checked ? 1 : 0;
          }
        }
      } catch (error) {
        console.error('更新任务失败:', error);
        event.target.checked = !event.target.checked;
      }
    };

    // 打开项目文件夹
    const openFolder = async (projectId) => {
      try {
        await projectApi.openProjectFolder(projectId);
      } catch (error) {
        console.error('打开文件夹失败:', error);
      }
    };

    // 删除项目
    const deleteProject = async (projectId, projectTitle) => {
      if (!confirm(`确定要删除项目【${projectTitle}】吗？\n此操作将同时删除数据库记录和本地物理文件夹！`)) {
        return;
      }

      try {
        const result = await projectApi.deleteProject(projectId);
        if (result.status === 'success') {
          const index = projects.value.findIndex(p => p.id === projectId);
          if (index > -1) {
            projects.value.splice(index, 1);
          }
        }
      } catch (error) {
        console.error('删除项目失败:', error);
      }
    };

    // 初始化
    onMounted(async () => {
      await loadProjects();
      await loadTags();
    });

    return {
      projects,
      tags,
      currentView,
      selectedTagIds,
      newProject,
      newTagName,
      filteredProjects,
      tabBtnClass,
      getTagClass,
      switchTab,
      toggleTagSelection,
      addProject,
      addNewTagToPool,
      deleteTagFromPool,
      handleToggle,
      openFolder,
      deleteProject
    };
  }
};
</script>

<style scoped>
/* 删除标签按钮 - hover 时显示 */
.delete-tag-btn {
  @apply absolute -right-1 -top-1 bg-red-500 text-white w-4 h-4 rounded-full
    flex items-center justify-center text-[10px]
    opacity-0 group-hover:opacity-100 transition-all
    transform scale-75 group-hover:scale-100 shadow-sm;
}

/* 类型标签 */
.type-badge {
  @apply px-2 py-0.5 bg-gray-100 rounded text-[10px] text-gray-500
    font-mono uppercase tracking-tight;
}

/* 完成徽章 */
.finish-badge {
  @apply text-[10px] text-green-600 bg-green-50 px-1.5 py-0.5 rounded
    border border-green-200 font-bold uppercase tracking-wider self-center;
}
</style>