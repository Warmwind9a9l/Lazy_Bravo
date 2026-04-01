<template>
  <div class="detail-page">
    <!-- 左侧边栏 -->
    <aside class="sidebar-left glass">
      <div class="sidebar-header">
        <router-link to="/" class="back-link">← Back</router-link>
        <h2 class="project-title">{{ project?.main_title }}</h2>

        <!-- 进度条 -->
        <ProgressBar
          v-if="tasks.length > 0"
          :completed="completedTaskCount"
          :total="tasks.length"
        />
      </div>

      <TaskList :tasks="tasks" @toggle="toggleTask" />

      <TagManager
        :project-tags="projectTags"
        :all-tags="tagStore.tags"
        :project-tag-ids="projectTagIds"
        @toggle="handleTagToggle"
      />
    </aside>

    <!-- 中间编辑区 -->
    <main class="editor-main" :class="{ fullscreen: isFullscreen }">
      <header class="editor-header glass-light">
        <div class="editor-info">
          <span class="editor-label">项目文案区</span>
          <span :class="['save-hint', { visible: saveStatusVisible }]">✓ 已保存</span>
          <span class="word-count">{{ wordCount }} 字</span>
        </div>
        <div class="editor-actions">
          <button class="icon-btn" @click="toggleFullscreen">
            <i :class="isFullscreen ? 'fas fa-compress' : 'fas fa-expand'" />
          </button>
          <button class="icon-btn" @click="openFolder">
            📂
          </button>
        </div>
      </header>

      <div class="editor-container">
        <div class="file-tabs-wrapper">
          <FileTabs :files="txtFiles" :current-id="currentFileId" @switch="switchFile" />
        </div>
        <textarea
          v-model="editorContent"
          class="editor"
          placeholder="在这里输入脚本文案..."
          @input="handleInput"
        />
      </div>
    </main>

    <!-- 右侧边栏 -->
    <aside class="sidebar-right glass">
      <!-- AI 创意增强 -->
      <section>
        <h3 class="section-title">AI 创意增强</h3>
        <div class="ai-grid">
          <button class="ai-btn" @click="callAI">
            <div class="ai-icon"><i class="fas fa-magic" /></div>
            <div class="ai-info">
              <p class="ai-title">一键1润色</p>
              <p class="ai-desc">优化当前文案</p>
            </div>
          </button>
        </div>
      </section>

      <!-- 抖音发布信息 -->
      <section v-if="douyinTitle || douyinTags">
        <h3 class="section-title">抖音发布信息</h3>
        <div class="douyin-card">
          <div v-if="douyinTitle" class="douyin-item">
            <label class="douyin-label">标题</label>
            <div class="douyin-content">
              <span>{{ douyinTitle }}</span>
              <button class="copy-btn" @click="copyToClipboard(douyinTitle, '标题')">
                <i class="fas fa-copy" />
              </button>
            </div>
          </div>
          <div v-if="douyinTags" class="douyin-item">
            <label class="douyin-label">标签</label>
            <div class="douyin-content">
              <span class="tags-text">{{ douyinTags }}</span>
              <button class="copy-btn" @click="copyToClipboard(douyinTags, '标签')">
                <i class="fas fa-copy" />
              </button>
            </div>
          </div>
        </div>
      </section>

      <!-- 封面预览 -->
      <section v-if="coverUrl">
        <h3 class="section-title">封面预览</h3>
        <div class="cover-wrapper group">
          <img :src="coverUrl" alt="封面" class="cover-img" @click="openLightbox(coverUrl)">
          <button class="refresh-btn" @click="checkCover">
            <i class="fas fa-sync-alt text-xs" />
          </button>
        </div>
      </section>

      <!-- 音频试听 -->
      <section v-if="hasAudio">
        <h3 class="section-title">音频试听</h3>
        <div class="audio-wrapper">
          <audio :src="audioUrl" controls class="audio-player" @loadedmetadata="onAudioLoaded" />
          <p class="audio-info" v-if="audioDuration">时长: {{ audioDuration }} 秒</p>
        </div>
      </section>

      <!-- 自动化流水线 -->
      <section>
        <h3 class="section-title">自动化</h3>
        <div class="auto-grid">
          <button class="auto-btn" @click="generateCover">
            <div class="auto-icon">
              <i class="fas fa-image" />
            </div>
            <div class="auto-info">
              <p class="auto-title">生成封面</p>
              <p class="auto-desc">调用 PS 模板</p>
            </div>
          </button>

          <button class="auto-btn" @click="generateTts">
            <div class="auto-icon">
              <i class="fas fa-microphone" />
            </div>
            <div class="auto-info">
              <p class="auto-title">生成配音</p>
              <p class="auto-desc">使用当前文案</p>
            </div>
          </button>
        </div>
      </section>
    </aside>

    <Lightbox :visible="lightboxVisible" :image-url="lightboxUrl" @close="closeLightbox" />
    <ConfirmDialog />
    <ProgressOverlay
      :visible="progressVisible"
      :title="progressTitle"
      :progress="progressValue"
      :message="progressMessage"
      :icon="progressIcon"
    />
  </div>
</template>

<script setup lang="ts">
/**
 * 项目详情页面 - 玻璃态设计
 */
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute } from 'vue-router';
import { useTagStore, useProjectStore } from '@/stores';
import { projectApi, taskApi, fileApi, tagApi, autoApi, difyApi } from '@/api';
import { getAudioUrl } from '@/api/file';
import { useToast } from 'vue-toastification';
import { useKeyboard } from '@/composables/useKeyboard';
import { usePolling } from '@/composables/usePolling';
import type { Project, Task, TxtFile, TtsStatusResponse } from '@/types';

import TaskList from '@/components/TaskList.vue';
import TagManager from '@/components/TagManager.vue';
import FileTabs from '@/components/FileTabs.vue';
import ProgressBar from '@/components/ProgressBar.vue';
import Lightbox from '@/components/Lightbox.vue';
import ConfirmDialog from '@/components/common/ConfirmDialog.vue';
import ProgressOverlay from '@/components/ProgressOverlay.vue';

// Route
const route = useRoute();
const projectId = route.params.id as string;

// Stores
const tagStore = useTagStore();
const projectStore = useProjectStore();
const toast = useToast();

// State
const project = ref<Project | null>(null);
const tasks = ref<Task[]>([]);
const txtFiles = ref<TxtFile[]>([]);
const projectTagIds = ref(new Set<number>());

const currentFileId = ref('');
const editorContent = ref('');
const douyinTitle = ref('');
const douyinTags = ref('');
const saveTimeout = ref<number | null>(null);
const saveStatusVisible = ref(false);
const isFullscreen = ref(false);

const coverUrl = ref('');
const lightboxVisible = ref(false);
const lightboxUrl = ref('');

// 进度条状态
const progressVisible = ref(false);
const progressTitle = ref('');
const progressValue = ref(0);
const progressMessage = ref('');
const progressIcon = ref<'cover' | 'tts' | 'default'>('default');

// 音频相关状态
const hasAudio = ref(false);
const audioUrl = computed(() => getAudioUrl(projectId));
const audioDuration = ref(0);
const isGeneratingTts = ref(false);

// 轮询 Hook
const { simulateProgress } = usePolling();

// Computed
const projectTags = computed(() => tagStore.tags.filter(t => projectTagIds.value.has(t.id)));
const completedTaskCount = computed(() => tasks.value.filter(t => t.is_completed === 1).length);
const wordCount = computed(() => editorContent.value.replace(/\s/g, '').length);

// Methods - 数据加载
const loadProject = async () => {
  const data = await projectApi.getProjectDetail(projectId);
  project.value = data.project;
  tasks.value = data.tasks;
  txtFiles.value = data.txt_files;
  projectTagIds.value = new Set(data.project.tag_ids || []);

  if (txtFiles.value.length > 0) {
    currentFileId.value = txtFiles.value[0].id;
    await loadFileContent(txtFiles.value[0].id);
  }
};

const loadFileContent = async (fileId: string) => {
  const file = txtFiles.value.find(f => f.id === fileId);
  if (!file) return;
  const data = await fileApi.getFileContent(projectId, file.file_name);
  if (data.status === 'success') {
    editorContent.value = data.content;
    douyinTitle.value = data.douyin_title || '';
    douyinTags.value = data.douyin_tags || '';
  }
};

// Methods - 文件操作
const saveFile = async () => {
  if (!currentFileId.value) return;
  await fileApi.saveFileContent({ project_id: projectId, file_id: currentFileId.value, content: editorContent.value });
  saveStatusVisible.value = true;
  setTimeout(() => saveStatusVisible.value = false, 2000);
};

const handleInput = () => {
  if (saveTimeout.value) clearTimeout(saveTimeout.value);
  saveTimeout.value = window.setTimeout(saveFile, 1000);
};

const switchFile = async (file: TxtFile) => {
  if (currentFileId.value === file.id) return;
  await saveFile();
  currentFileId.value = file.id;
  await loadFileContent(file.id);
};

// Methods - 任务操作
const toggleTask = async (taskId: number, checked: boolean) => {
  const result = await taskApi.updateTask({ id: taskId, completed: checked ? 1 : 0 });
  if (result.status === 'success') {
    const task = tasks.value.find(t => t.id === taskId);
    if (task) task.is_completed = checked ? 1 : 0;
    await loadProject();
  }
};

// Methods - 标签操作
const handleTagToggle = async (tagId: number, isActive: boolean) => {
  if (isActive) {
    await tagApi.removeTagFromProject(projectId, tagId);
    projectTagIds.value.delete(tagId);
  } else {
    await tagApi.addTagToProject(projectId, tagId);
    projectTagIds.value.add(tagId);
  }
};

// Methods - 其他操作
const openFolder = () => projectStore.openProjectFolder(projectId);

const callAI = async () => {
  // 先保存当前内容
  await saveFile();

  progressTitle.value = 'AI 文案生成';
  progressIcon.value = 'default';
  progressVisible.value = true;
  progressValue.value = 0;
  progressMessage.value = '正在生成文案...';

  try {
    const res = await difyApi.generateByProject(projectId);

    progressValue.value = 100;
    progressMessage.value = '生成完成';

    if (res.content) {
      editorContent.value = res.content;
      douyinTitle.value = res.douyin_title || '';
      douyinTags.value = res.douyin_tags || '';
      toast.success('文案生成成功');
    } else {
      toast.warning('文案内容为空，请检查工作流配置');
    }

    setTimeout(() => {
      progressVisible.value = false;
    }, 500);
  } catch (error) {
    progressVisible.value = false;
    toast.error('文案生成失败');
  }
};

// 复制到剪贴板
const copyToClipboard = async (text: string, label: string) => {
  try {
    await navigator.clipboard.writeText(text);
    toast.success(`${label}已复制`);
  } catch {
    toast.error('复制失败');
  }
};

const toggleFullscreen = () => { isFullscreen.value = !isFullscreen.value; };

const checkCover = () => {
  const url = `http://localhost:5001/media/${projectId}/get_cover?v=${Date.now()}`;
  const img = new window.Image();
  img.src = url;
  img.onload = () => coverUrl.value = url;
  img.onerror = () => coverUrl.value = '';
};

const checkAudio = async () => {
  try {
    const response = await fetch(audioUrl.value, { method: 'HEAD' });
    if (response.ok) {
      hasAudio.value = true;
      // 获取音频时长需要加载音频
      const audio = new Audio(audioUrl.value);
      audio.addEventListener('loadedmetadata', () => {
        audioDuration.value = Math.round(audio.duration);
      });
    } else {
      hasAudio.value = false;
    }
  } catch {
    hasAudio.value = false;
  }
};

const onAudioLoaded = (e: Event) => {
  const audio = e.target as HTMLAudioElement;
  audioDuration.value = Math.round(audio.duration);
};

const generateCover = async () => {
  progressTitle.value = '生成封面';
  progressIcon.value = 'cover';
  progressVisible.value = true;
  progressValue.value = 0;
  progressMessage.value = '准备中...';

  await simulateProgress(
    async () => {
      try {
        const res = await autoApi.generateCover(projectId);
        return res.status === 'success';
      } catch {
        return false;
      }
    },
    '封面生成',
    {
      onProgress: (p, m) => {
        progressValue.value = p;
        progressMessage.value = m;
      },
      onComplete: () => {
        setTimeout(checkCover, 1000);
        toast.success('封面生成成功');
      },
      onError: (msg) => {
        toast.error(msg || '生成失败');
      }
    }
  );

  progressVisible.value = false;
};

const generateTts = async () => {
  await saveFile();

  progressTitle.value = '生成配音';
  progressIcon.value = 'tts';
  progressVisible.value = true;
  progressValue.value = 0;
  progressMessage.value = '准备中...';
  isGeneratingTts.value = true;

  // 启动 TTS 任务
  try {
    await autoApi.generateTTS(projectId);
  } catch {
    progressVisible.value = false;
    isGeneratingTts.value = false;
    toast.error('启动任务失败');
    return;
  }

  // 轮询任务状态
  const maxAttempts = 240; // 2 分钟
  const interval = 1000; // 1 秒
  let attempts = 0;

  while (attempts < maxAttempts) {
    attempts++;
    await new Promise(resolve => setTimeout(resolve, interval));

    const status: TtsStatusResponse = await autoApi.getTtsStatus(projectId);

    // 更新进度显示
    const progress = Math.min(90, (attempts / maxAttempts) * 100);
    progressValue.value = progress;
    progressMessage.value = `正在生成配音... ${Math.round(progress)}%`;

    if (status.status === 'completed') {
      progressValue.value = 100;
      progressMessage.value = '配音生成完成';
      isGeneratingTts.value = false;

      // 更新音频状态
      hasAudio.value = true;
      audioDuration.value = status.result?.voice_duration || 0;

      setTimeout(() => {
        progressVisible.value = false;
        toast.success(`配音生成完成，时长 ${audioDuration.value} 秒`);
      }, 500);
      return;
    }

    if (status.status === 'failed') {
      progressVisible.value = false;
      isGeneratingTts.value = false;
      toast.error(status.error || '生成失败');
      return;
    }
  }

  // 超时
  progressVisible.value = false;
  isGeneratingTts.value = false;
  toast.error('生成超时，请稍后检查');
};

// Methods - Lightbox
const openLightbox = (url: string) => {
  lightboxUrl.value = url;
  lightboxVisible.value = true;
  document.body.style.overflow = 'hidden';
};
const closeLightbox = () => {
  lightboxVisible.value = false;
  document.body.style.overflow = '';
};

// Keyboard shortcuts
const { onKey } = useKeyboard();
onKey('ctrl+s', () => saveFile());
onKey('escape', () => {
  if (lightboxVisible.value) closeLightbox();
  else if (isFullscreen.value) isFullscreen.value = false;
});

// Lifecycle
onMounted(async () => {
  await tagStore.loadTags();
  await loadProject();
  checkCover();
  checkAudio();
});

onUnmounted(() => {
  if (saveTimeout.value) clearTimeout(saveTimeout.value);
});
</script>

<style scoped>
.detail-page {
  @apply flex h-screen overflow-hidden;
}

/* 左侧边栏 */
.sidebar-left {
  @apply w-72 flex flex-col border-r;
  border-color: rgba(255, 255, 255, 0.3);
}
.sidebar-header {
  @apply p-6 border-b;
  border-color: rgba(255, 255, 255, 0.3);
}
.back-link {
  @apply text-xs font-semibold uppercase tracking-widest transition-all duration-300 px-3 py-1.5 rounded-lg inline-block;
  background: rgba(30, 58, 95, 0.08);
  color: #1e3a5f;
}
.back-link:hover {
  background: rgba(30, 58, 95, 0.12);
}
.project-title {
  @apply text-xl font-bold text-gray-800 mt-4 truncate block;
}

/* 中间编辑区 */
.editor-main {
  @apply flex-1 flex flex-col transition-all duration-300;
  background: rgba(255, 255, 255, 0.5);
}
.editor-main.fullscreen {
  @apply fixed inset-0 z-50 w-full h-full;
}
.editor-header {
  @apply h-16 px-8 flex items-center justify-between shrink-0;
}
.editor-info {
  @apply flex items-center gap-4;
}
.editor-label {
  @apply text-sm font-semibold text-gray-500;
}
.save-hint {
  @apply text-xs font-medium px-2.5 py-1 rounded-lg opacity-0 transition-all duration-300;
  background: rgba(56, 239, 125, 0.15);
  color: #059669;
}
.save-hint.visible {
  @apply opacity-100;
}
.word-count {
  @apply text-xs text-gray-400 font-mono px-2.5 py-1 rounded-lg;
  background: rgba(30, 58, 95, 0.06);
}
.editor-actions {
  @apply flex gap-2;
}
.icon-btn {
  @apply w-9 h-9 flex items-center justify-center rounded-xl transition-all duration-300;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #6b7280;
}
.icon-btn:hover {
  background: rgba(30, 58, 95, 0.08);
  border-color: rgba(30, 58, 95, 0.2);
  color: #1e3a5f;
}
.editor-container {
  @apply flex-1 flex flex-col overflow-hidden;
}
.file-tabs-wrapper {
  @apply border-b px-4 py-3;
  border-color: rgba(255, 255, 255, 0.3);
  background: rgba(255, 255, 255, 0.3);
}
.editor {
  @apply flex-1 p-8 text-lg leading-relaxed outline-none resize-none placeholder-gray-300;
  background: transparent;
  color: #374151;
}

/* 右侧边栏 */
.sidebar-right {
  @apply w-72 p-6 space-y-6 overflow-y-auto border-l;
  border-color: rgba(255, 255, 255, 0.3);
}
.section-title {
  @apply text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4;
}

/* AI 卡片 */
.ai-grid {
  @apply grid gap-3;
}
.ai-btn {
  @apply flex items-center gap-3 p-4 rounded-2xl transition-all duration-300;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4);
}
.ai-btn:hover {
  border-color: rgba(30, 58, 95, 0.25);
  box-shadow: 0 8px 32px rgba(30, 58, 95, 0.1);
}
.ai-icon {
  @apply text-lg;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.ai-title {
  @apply text-sm font-bold text-gray-800;
}
.ai-desc {
  @apply text-[10px] text-gray-400;
}

/* 抖音发布信息 */
.douyin-card {
  @apply rounded-2xl p-4 space-y-3;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4);
}
.douyin-item {
  @apply space-y-1;
}
.douyin-label {
  @apply text-[10px] font-bold text-gray-400 uppercase tracking-wider;
}
.douyin-content {
  @apply flex items-start gap-2;
}
.douyin-content span {
  @apply flex-1 text-sm text-gray-700 break-all;
}
.douyin-content .tags-text {
  @apply text-xs leading-relaxed;
}
.copy-btn {
  @apply w-7 h-7 flex items-center justify-center rounded-lg shrink-0 transition-all duration-300;
  background: rgba(30, 58, 95, 0.08);
  color: #6b7280;
}
.copy-btn:hover {
  background: rgba(30, 58, 95, 0.15);
  color: #1e3a5f;
}

/* 封面预览 */
.cover-wrapper {
  @apply relative rounded-2xl overflow-hidden;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4);
}
.cover-img {
  @apply w-full h-auto cursor-zoom-in hover:opacity-90 transition;
}
.refresh-btn {
  @apply absolute bottom-3 right-3 w-9 h-9 flex items-center justify-center rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300;
  background: rgba(30, 58, 95, 0.85);
  backdrop-filter: blur(8px);
  color: white;
}

/* 音频试听 */
.audio-wrapper {
  @apply rounded-2xl overflow-hidden p-4;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4);
}
.audio-player {
  @apply w-full;
}
.audio-info {
  @apply text-xs text-gray-500 mt-2 text-center;
}

/* 自动化按钮 */
.auto-grid {
  @apply grid gap-3;
}
.auto-btn {
  @apply flex items-center gap-3 p-4 rounded-2xl transition-all duration-300;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.4);
}
.auto-btn:hover:not(.disabled) {
  border-color: rgba(30, 58, 95, 0.25);
  background: rgba(30, 58, 95, 0.04);
}
.auto-btn.disabled {
  @apply opacity-50 cursor-not-allowed;
}
.auto-icon {
  @apply text-lg text-blue-400;
}
.auto-title {
  @apply text-sm font-bold;
}
.auto-desc {
  @apply text-[10px] opacity-60;
}
</style>