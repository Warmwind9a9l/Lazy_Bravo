<template>
  <div class="flex h-screen overflow-hidden bg-gray-50">
    <!-- 左侧边栏 - 任务和标签 -->
    <aside class="w-72 bg-white border-r border-gray-200 flex flex-col">
      <div class="p-6 border-b">
        <router-link to="/" class="text-xs text-blue-500 hover:text-blue-700 font-bold tracking-widest uppercase">
          ← Back to Dashboard
        </router-link>
        <h2 id="proj-title" class="text-xl font-black text-gray-800 mt-4 truncate">
          {{ project.main_title }}
        </h2>
      </div>

      <!-- 任务列表 -->
      <div id="task-list" class="flex-1 overflow-y-auto p-4 space-y-2">
        <div
          v-for="task in tasks"
          :key="task.id"
          class="task-item-wrapper"
        >
          <input
            type="checkbox"
            :checked="task.is_completed === 1"
            class="w-4 h-4 rounded border-gray-300 text-blue-600 focus:ring-0"
            @change="toggleTask(task.id, $event.target.checked)"
          >
          <span :class="[task.is_completed === 1 ? 'task-done' : '', 'ml-3 text-sm text-gray-600']">
            {{ task.task_name }}
          </span>
        </div>
      </div>

      <!-- 标签管理区 -->
      <div class="px-6 py-6 border-t bg-gray-50/80">
        <h3 class="text-[11px] font-black text-gray-500 uppercase tracking-widest mb-4">项目标签</h3>

        <div id="project-tags-container" class="flex flex-wrap gap-2.5 min-h-[32px]">
          <span
            v-for="tag in projectTags"
            :key="tag.id"
            class="tag-project-detail"
          >
            <span class="opacity-40 text-[9px]">#</span>{{ tag.name }}
          </span>
        </div>

        <div class="relative mt-5">
          <button
            @click="toggleTagSelector"
            class="btn-tag"
          >
            <i class="fas fa-tags"></i> 管理所有标签
          </button>

          <div
            id="tag-selector-panel"
            :class="['tag-selector-panel', tagSelectorVisible ? '' : 'hidden']"
          >
            <p class="text-[10px] text-gray-400 mb-3 uppercase font-bold tracking-tighter">
              点击标签进行快速增减
            </p>
            <div id="all-tags-pool" class="flex flex-wrap gap-2 max-h-60 overflow-y-auto pr-1">
              <button
                v-for="tag in allTags"
                :key="tag.id"
                :class="getTagButtonClass(tag.id)"
                @click="handleTagClick(tag.id, projectTagIds.has(tag.id))"
              >
                {{ tag.name }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </aside>

    <!-- 中间编辑区 -->
    <main class="flex-1 flex flex-col bg-white">
      <header class="h-16 border-b border-gray-100 px-8 flex items-center justify-between bg-white z-10">
        <div class="flex items-center gap-4">
          <span class="text-sm font-bold text-gray-400">项目文案区</span>
          <span id="save-status" class="text-[10px] text-green-500 font-medium opacity-0 transition-opacity">
            已自动保存
          </span>
        </div>
        <button @click="openProjectFolder" class="btn-sm">
          📂 打开物理目录
        </button>
      </header>

      <div class="flex-1 p-8 overflow-y-auto">
        <header class="h-16 border-b border-gray-100 bg-white flex items-center px-4 overflow-hidden">
          <input type="hidden" id="current-file-id" v-model="currentFileId">

          <div class="flex items-center gap-2 overflow-x-auto no-scrollbar py-2" id="file-tabs">
            <button
              v-for="f in txtFiles"
              :key="f.id"
              @click="switchFile(f)"
              :id="`tab-${f.id}`"
              :class="getFileTabClass(f.id)"
              :data-file-id="f.id"
            >
              <i class="far fa-file-alt opacity-50"></i>
              <span class="max-w-[120px] truncate">{{ f.file_name }}</span>
            </button>
            <span v-if="txtFiles.length === 0" class="text-xs text-gray-400 italic">暂无可选文本文件</span>
          </div>
        </header>
        <textarea
          id="editor"
          v-model="editorContent"
          @input="handleEditorInput"
          class="w-full h-full text-lg leading-relaxed text-gray-700 outline-none resize-none placeholder-gray-200"
          placeholder="在这里输入脚本文案..."
        ></textarea>
      </div>
    </main>

    <!-- 右侧边栏 - AI 功能和自动化 -->
    <aside class="w-72 bg-gray-50 border-l border-gray-200 p-6 space-y-8">
      <!-- AI 创意增强 -->
      <section>
        <h3 class="section-title">AI 创意增强</h3>
        <div class="grid gap-3">
          <button @click="callAI('rewrite')" class="ai-card">
            <div class="text-blue-500 group-hover:scale-110 transition">
              <i class="fas fa-magic"></i>
            </div>
            <div class="text-left">
              <p class="text-sm font-bold text-gray-800">一键润色</p>
              <p class="text-[10px] text-gray-400">优化当前文案语气</p>
            </div>
          </button>
        </div>
      </section>

      <!-- 封面预览 -->
      <section id="preview-section" :class="[coverPreviewUrl ? '' : 'hidden']">
        <h3 class="section-title">封面预览</h3>
        <div class="cover-preview-wrapper">
          <img
            id="cover-preview"
            :src="coverPreviewUrl"
            alt="封面预览"
            class="w-full h-auto object-cover cursor-zoom-in hover:opacity-90 transition"
            @click="openLightbox(coverPreviewUrl)"
          >
          <button
            @click="checkPreview"
            class="cover-refresh-btn"
          >
            <i class="fas fa-sync-alt text-xs"></i>
          </button>
        </div>
      </section>

      <!-- 自动化流水线 -->
      <section>
        <h3 class="section-title">自动化流水线</h3>
        <div class="grid gap-3">
          <!-- 生成封面 -->
          <button
            id="btn-ps"
            @click="runAuto('ps_cover')"
            :disabled="isRunningAuto"
            class="auto-btn"
          >
            <div v-if="isRunningAuto" class="text-blue-400 group-hover:text-blue-300">
              <i class="fas fa-spinner fa-spin"></i>
            </div>
            <div v-else class="text-blue-400 group-hover:text-blue-300">
              <i class="fas fa-image"></i>
            </div>
            <div class="text-left">
              <p class="text-sm font-bold">{{ isRunningAuto ? '正在调用 PS...' : '同步生成封面' }}</p>
              <p class="text-[10px] opacity-60">调用本地 PS 模板</p>
            </div>
          </button>

          <!-- 生成配音 -->
          <button
            id="btn-tts"
            @click="runTTS"
            :disabled="isRunningTTS"
            class="auto-btn"
          >
            <div v-if="isRunningTTS" class="text-blue-400 group-hover:text-blue-300">
              <i class="fas fa-spinner fa-spin"></i>
            </div>
            <div v-else class="text-blue-400 group-hover:text-blue-300">
              <i class="fas fa-microphone"></i>
            </div>
            <div class="text-left">
              <p class="text-sm font-bold">{{ isRunningTTS ? '正在生成配音...' : '自动生成配音' }}</p>
              <p class="text-[10px] opacity-60">使用当前编辑的文案</p>
            </div>
          </button>
        </div>
      </section>
    </aside>

    <!-- 大图预览遮罩 -->
    <div
      id="image-overlay"
      :class="['fixed inset-0 bg-black/90 z-[100] flex items-center justify-center p-4 cursor-zoom-out', lightboxVisible ? '' : 'hidden']"
      @click="closeLightbox"
    >
      <button class="absolute top-6 right-6 text-white text-3xl hover:text-gray-300 transition">
        <i class="fas fa-times"></i>
      </button>
      <img
        id="full-res-image"
        :src="lightboxImageUrl"
        class="max-w-full max-h-full rounded-lg shadow-2xl transition-transform duration-300"
        @click.stop
      >
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { projectApi, taskApi, fileApi, tagApi, autoApi } from '../api';

export default {
  name: 'ProjectDetail',
  props: {
    id: {
      type: String,
      required: true
    }
  },
  setup(props) {
    const project = ref({});
    const tasks = ref([]);
    const files = ref([]);
    const txtFiles = ref([]);
    const allTags = ref([]);
    const projectTagIds = ref(new Set());
    const currentFileId = ref('');
    const editorContent = ref('');
    const saveTimeout = ref(null);
    const tagSelectorVisible = ref(false);
    const coverPreviewUrl = ref('');
    const lightboxVisible = ref(false);
    const lightboxImageUrl = ref('');
    const isRunningAuto = ref(false);
    const isRunningTTS = ref(false);

    // 计算项目标签
    const projectTags = computed(() => {
      return allTags.value.filter(tag => projectTagIds.value.has(tag.id));
    });

    // 获取标签按钮样式类
    const getTagButtonClass = (tagId) => {
      const baseClass = 'text-[11px] px-3 py-2 rounded-xl transition-all duration-300';
      const activeClass = 'bg-blue-600 text-white shadow-md shadow-blue-200 ring-2 ring-blue-100 ring-offset-1 transform scale-105';
      const inactiveClass = 'bg-gray-50 text-gray-400 border border-gray-100 hover:bg-white hover:text-blue-500 hover:border-blue-200 hover:shadow-sm';
      return [baseClass, projectTagIds.value.has(tagId) ? activeClass : inactiveClass];
    };

    // 获取文件 Tab 样式类
    const getFileTabClass = (fileId) => {
      const baseClass = 'file-tab group';
      const activeClass = 'active';
      const inactiveClass = 'inactive';
      return [baseClass, currentFileId.value === fileId ? activeClass : inactiveClass];
    };

    // 加载项目详情
    const loadProjectDetail = async () => {
      try {
        const data = await projectApi.getProjectDetail(props.id);
        project.value = data.project;
        tasks.value = data.tasks;
        files.value = data.files;
        txtFiles.value = data.txt_files;

        if (txtFiles.value.length > 0) {
          currentFileId.value = txtFiles.value[0].id;
          await loadFileContent(txtFiles.value[0].id);
        }
      } catch (error) {
        console.error('加载项目详情失败:', error);
      }
    };

    // 加载标签
    const loadTags = async () => {
      try {
        const data = await tagApi.getAllTags();
        allTags.value = data;

        // 设置项目标签
        if (project.value.tag_ids) {
          projectTagIds.value = new Set(project.value.tag_ids);
        }
      } catch (error) {
        console.error('加载标签失败:', error);
      }
    };

    // 加载文件内容
    const loadFileContent = async (filename) => {
      try {
        const data = await fileApi.getFileContent(props.id, filename);
        if (data.status === 'success') {
          editorContent.value = data.content;
        }
      } catch (error) {
        console.error('加载文件内容失败:', error);
      }
    };

    // 保存文件内容
    const saveFileContent = async () => {
      try {
        await fileApi.saveFileContent({
          project_id: props.id,
          file_id: currentFileId.value,
          content: editorContent.value
        });

        // 显示保存成功提示
        const saveStatus = document.getElementById('save-status');
        if (saveStatus) {
          saveStatus.style.opacity = '1';
          setTimeout(() => {
            saveStatus.style.opacity = '0';
          }, 2000);
        }
      } catch (error) {
        console.error('保存文件内容失败:', error);
      }
    };

    // 处理编辑器输入
    const handleEditorInput = () => {
      clearTimeout(saveTimeout.value);
      saveTimeout.value = setTimeout(saveFileContent, 1000);
    };

    // 切换文件
    const switchFile = async (file) => {
      if (currentFileId.value === file.id) return;

      // 先保存当前文件
      await saveFileContent();

      currentFileId.value = file.id;
      await loadFileContent(file.id);
    };

    // 切换任务状态
    const toggleTask = async (taskId, done) => {
      try {
        const result = await taskApi.updateTask({
          id: taskId,
          completed: done ? 1 : 0
        });

        if (result.status === 'success') {
          // 更新本地任务状态
          const task = tasks.value.find(t => t.id === taskId);
          if (task) {
            task.is_completed = done ? 1 : 0;
          }

          // 重新加载项目状态
          await loadProjectDetail();
        }
      } catch (error) {
        console.error('更新任务失败:', error);
      }
    };

    // 打开项目文件夹
    const openProjectFolder = async () => {
      try {
        await projectApi.openProjectFolder(props.id);
      } catch (error) {
        console.error('打开文件夹失败:', error);
      }
    };

    // 调用 AI 功能
    const callAI = (type) => {
      alert('AI 功能接口已调用，请查看后端日志。');
    };

    // 检查封面预览
    const checkPreview = () => {
      const imageUrl = `http://localhost:5001/media/${props.id}/get_cover?v=${new Date().getTime()}`;

      const img = new Image();
      img.src = imageUrl;

      img.onload = () => {
        coverPreviewUrl.value = imageUrl;
      };

      img.onerror = () => {
        coverPreviewUrl.value = '';
      };
    };

    // 运行自动化任务
    const runAuto = async (type) => {
      if (type === 'ps_cover') {
        isRunningAuto.value = true;

        try {
          const response = await autoApi.generateCover(props.id);

          if (response.status === 'success') {
            setTimeout(checkPreview, 1000);
          } else {
            alert('❌ 失败：' + response.message);
          }
        } catch (error) {
          alert('❌ 请求失败');
        } finally {
          isRunningAuto.value = false;
        }
      }
    };

    // 生成配音
    const runTTS = async () => {
      await saveFileContent();

      isRunningTTS.value = true;

      try {
        const response = await autoApi.generateTTS(props.id);

        if (response.status === 'success') {
          alert(`✅ 配音生成任务已启动\n请稍后在项目文件夹的 "03_成品" 目录中查看结果`);
        } else {
          alert('❌ 失败：' + response.message);
        }
      } catch (error) {
        alert('❌ 请求失败');
      } finally {
        isRunningTTS.value = false;
      }
    };

    // 打开大图预览
    const openLightbox = (src) => {
      lightboxImageUrl.value = src;
      lightboxVisible.value = true;
      document.body.style.overflow = 'hidden';
    };

    // 关闭大图预览
    const closeLightbox = () => {
      lightboxVisible.value = false;
      document.body.style.overflow = '';
    };

    // 切换标签选择器
    const toggleTagSelector = () => {
      tagSelectorVisible.value = !tagSelectorVisible.value;
    };

    // 处理标签点击
    const handleTagClick = async (tagId, isActive) => {
      try {
        if (isActive) {
          await tagApi.removeTagFromProject(props.id, tagId);
          projectTagIds.value.delete(tagId);
        } else {
          await tagApi.addTagToProject(props.id, tagId);
          projectTagIds.value.add(tagId);
        }
      } catch (error) {
        console.error('标签操作失败:', error);
      }
    };

    // 监听 ESC 键
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        closeLightbox();
      }
    };

    // 初始化
    onMounted(async () => {
      await loadProjectDetail();
      await loadTags();
      checkPreview();

      document.addEventListener('keydown', handleKeyDown);
    });

    // 清理
    onUnmounted(() => {
      document.removeEventListener('keydown', handleKeyDown);
      if (saveTimeout.value) {
        clearTimeout(saveTimeout.value);
      }
    });

    return {
      project,
      tasks,
      files,
      txtFiles,
      allTags,
      projectTagIds,
      projectTags,
      currentFileId,
      editorContent,
      tagSelectorVisible,
      coverPreviewUrl,
      lightboxVisible,
      lightboxImageUrl,
      isRunningAuto,
      isRunningTTS,
      getTagButtonClass,
      getFileTabClass,
      switchFile,
      handleEditorInput,
      toggleTask,
      openProjectFolder,
      callAI,
      checkPreview,
      runAuto,
      runTTS,
      openLightbox,
      closeLightbox,
      toggleTagSelector,
      handleTagClick
    };
  }
};
</script>

<style scoped>
/* 任务项包装器 */
.task-item-wrapper {
  @apply flex items-center p-3 rounded-xl hover:bg-gray-100 transition group cursor-pointer;
}

/* 任务完成样式 */
.task-done {
  @apply line-through opacity-50;
}

/* 项目标签详情 */
.tag-project-detail {
  @apply px-3 py-1.5 rounded-lg text-[11px] font-bold tracking-tight
    bg-gradient-to-br from-blue-50 to-blue-100/50 text-blue-600
    border border-blue-200/60 shadow-sm flex items-center gap-1.5
    animate-in fade-in zoom-in duration-300;
}

/* 标签选择器面板 */
.tag-selector-panel {
  @apply absolute bottom-full mb-2 left-0 w-64 bg-white border border-gray-200
    shadow-2xl rounded-2xl p-4 z-50;
}

/* 封面预览包装器 */
.cover-preview-wrapper {
  @apply relative group rounded-2xl overflow-hidden border border-gray-200
    shadow-sm bg-white;
}

.cover-preview-wrapper .cover-refresh-btn {
  @apply absolute bottom-2 right-2 bg-black/50 text-white p-2 rounded-full
    backdrop-blur-sm opacity-0 group-hover:opacity-100 transition;
}

/* 自动化按钮 */
.auto-btn {
  @apply flex items-center gap-3 p-4 bg-white border border-gray-200
    rounded-2xl hover:bg-gray-800 hover:text-white transition group shadow-sm;
}

/* 编辑器滚动条 */
#editor {
  scrollbar-width: thin;
  scrollbar-color: #e2e8f0 transparent;
}

/* 项目标签容器 */
#project-tags-container span {
  backdrop-filter: blur(4px);
  -webkit-font-smoothing: antialiased;
}

/* 入场动画 */
@keyframes fadeInScale {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}
.animate-tag {
  animation: fadeInScale 0.2s ease-out;
}
</style>
