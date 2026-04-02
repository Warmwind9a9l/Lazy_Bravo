<template>
  <div class="settings-page">
    <header class="settings-header">
      <router-link to="/" class="back-link">← 返回看板</router-link>
      <h1 class="page-title">系统设置</h1>
    </header>

    <div class="settings-card glass-card">
      <h2 class="section-title">路径配置</h2>

      <div class="form-group">
        <label class="form-label">项目存储目录 (ROOT_PATH)</label>
        <input
          v-model="rootPath"
          type="text"
          class="form-input"
          placeholder="项目文件存储位置"
        />
        <p class="form-hint">新创建的项目文件夹将在此目录下生成</p>
      </div>

      <div class="form-group">
        <label class="form-label">数据库目录 (DB_PATH)</label>
        <input
          v-model="dbPath"
          type="text"
          class="form-input"
          placeholder="数据库文件存储位置"
        />
        <p class="form-hint">项目数据库文件 creative_manager.db 的存储位置</p>
      </div>

      <div class="form-actions">
        <Button variant="secondary" @click="loadSettings">重置</Button>
        <Button variant="primary" @click="saveSettings">保存配置</Button>
      </div>

      <div v-if="saveMessage" :class="['save-message', saveStatus]">
        {{ saveMessage }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { settingsApi } from '@/api/settings';
import Button from '@/components/common/Button.vue';
import { useToast } from 'vue-toastification';

const toast = useToast();

const rootPath = ref('');
const dbPath = ref('');
const saveMessage = ref('');
const saveStatus = ref<'success' | 'error' | ''>('');

const loadSettings = async () => {
  try {
    const settings = await settingsApi.getSettings();
    rootPath.value = settings.root_path;
    dbPath.value = settings.db_path;
    saveMessage.value = '';
    saveStatus.value = '';
  } catch {
    toast.error('加载配置失败');
  }
};

const saveSettings = async () => {
  if (!rootPath.value.trim()) {
    toast.warning('项目存储目录不能为空');
    return;
  }
  if (!dbPath.value.trim()) {
    toast.warning('数据库目录不能为空');
    return;
  }

  try {
    await settingsApi.updateSettings({
      root_path: rootPath.value.trim(),
      db_path: dbPath.value.trim()
    });
    saveMessage.value = '配置已保存，重启后端服务后生效';
    saveStatus.value = 'success';
    toast.success('配置保存成功');
  } catch {
    saveMessage.value = '保存失败，请检查路径是否有效';
    saveStatus.value = 'error';
  }
};

onMounted(loadSettings);
</script>

<style scoped>
.settings-page {
  @apply max-w-2xl mx-auto p-6 md:p-10 min-h-screen;
}
.settings-header {
  @apply mb-8;
}
.back-link {
  @apply text-xs font-semibold uppercase tracking-widest transition-all duration-300 px-3 py-1.5 rounded-lg inline-block mb-4;
  background: rgba(30, 58, 95, 0.08);
  color: #1e3a5f;
}
.back-link:hover {
  background: rgba(30, 58, 95, 0.12);
}
.page-title {
  @apply text-2xl font-bold;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.settings-card {
  @apply p-8;
}
.section-title {
  @apply text-lg font-bold text-gray-800 mb-6;
}
.form-group {
  @apply mb-6;
}
.form-label {
  @apply block text-sm font-semibold text-gray-600 mb-2;
}
.form-input {
  @apply w-full px-4 py-3 rounded-xl border text-gray-800 outline-none transition-all duration-300;
  background: rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.5);
}
.form-input:focus {
  border-color: rgba(30, 58, 95, 0.3);
  box-shadow: 0 0 0 3px rgba(30, 58, 95, 0.1);
}
.form-hint {
  @apply text-xs text-gray-400 mt-2;
}
.form-actions {
  @apply flex gap-4 mt-8;
}
.save-message {
  @apply mt-4 px-4 py-3 rounded-xl text-sm font-medium;
}
.save-message.success {
  background: rgba(56, 239, 125, 0.15);
  color: #059669;
}
.save-message.error {
  background: rgba(239, 68, 68, 0.15);
  color: #dc2626;
}
</style>