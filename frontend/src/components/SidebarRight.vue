<template>
  <aside class="w-72 bg-gray-50 border-l border-gray-200 p-6 space-y-8">
    <!-- AI 创意增强 -->
    <section>
      <h3 class="section-title">AI 创意增强</h3>
      <div class="grid gap-3">
        <button class="ai-btn" @click="$emit('ai-call')">
          <div class="text-blue-500"><i class="fas fa-magic" /></div>
          <div class="text-left">
            <p class="text-sm font-bold text-gray-800">一键润色</p>
            <p class="text-[10px] text-gray-400">优化当前文案语气</p>
          </div>
        </button>
      </div>
    </section>

    <!-- 封面预览 -->
    <section v-if="coverUrl">
      <h3 class="section-title">封面预览</h3>
      <div class="cover-wrapper group">
        <img :src="coverUrl" alt="封面预览" class="w-full h-auto cursor-zoom-in hover:opacity-90" @click="$emit('preview', coverUrl)">
        <button class="refresh-btn" @click="$emit('refresh')">
          <i class="fas fa-sync-alt text-xs" />
        </button>
      </div>
    </section>

    <!-- 自动化流水线 -->
    <section>
      <h3 class="section-title">自动化流水线</h3>
      <div class="grid gap-3">
        <button :disabled="isRunningCover" :class="['auto-btn', { disabled: isRunningCover }]" @click="$emit('generate-cover')">
          <div class="text-blue-400">
            <i :class="isRunningCover ? 'fas fa-spinner fa-spin' : 'fas fa-image'" />
          </div>
          <div class="text-left">
            <p class="text-sm font-bold">{{ isRunningCover ? '正在调用 PS...' : '同步生成封面' }}</p>
            <p class="text-[10px] opacity-60">调用本地 PS 模板</p>
          </div>
        </button>

        <button :disabled="isRunningTts" :class="['auto-btn', { disabled: isRunningTts }]" @click="$emit('generate-tts')">
          <div class="text-blue-400">
            <i :class="isRunningTts ? 'fas fa-spinner fa-spin' : 'fas fa-microphone'" />
          </div>
          <div class="text-left">
            <p class="text-sm font-bold">{{ isRunningTts ? '正在生成配音...' : '自动生成配音' }}</p>
            <p class="text-[10px] opacity-60">使用当前编辑的文案</p>
          </div>
        </button>
      </div>
    </section>
  </aside>
</template>

<script setup lang="ts">
/**
 * 右侧边栏 - AI功能和自动化
 */
defineProps<{
  coverUrl: string;
  isRunningCover: boolean;
  isRunningTts: boolean;
}>();

defineEmits<{
  'ai-call': [];
  preview: [url: string];
  refresh: [];
  'generate-cover': [];
  'generate-tts': [];
}>();
</script>

<style scoped>
.section-title {
  @apply text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4;
}
.ai-btn {
  @apply flex items-center gap-3 p-4 bg-white border rounded-2xl shadow-sm hover:border-blue-400 transition;
}
.cover-wrapper {
  @apply relative rounded-2xl overflow-hidden border shadow-sm bg-white;
}
.refresh-btn {
  @apply absolute bottom-2 right-2 bg-black/50 text-white p-2 rounded-full backdrop-blur-sm opacity-0 group-hover:opacity-100 transition;
}
.auto-btn {
  @apply flex items-center gap-3 p-4 bg-white border rounded-2xl shadow-sm hover:bg-gray-800 hover:text-white transition;
}
.auto-btn.disabled {
  @apply opacity-50 cursor-not-allowed;
}
</style>