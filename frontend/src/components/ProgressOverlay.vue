<template>
  <Transition name="scale">
    <div v-if="visible" class="progress-overlay" @click.self="handleCancel">
      <div class="progress-card glass-card">
        <div class="progress-header">
          <div class="progress-icon">
            <i :class="iconClass" />
          </div>
          <span class="progress-title">{{ title }}</span>
        </div>

        <div class="progress-track">
          <div class="progress-fill" :style="{ width: `${progress}%` }" />
        </div>

        <div class="progress-info">
          <span class="progress-percent">{{ Math.round(progress) }}%</span>
          <span class="progress-message">{{ message }}</span>
        </div>

        <button
          v-if="showCancel"
          class="cancel-btn"
          @click="handleCancel"
        >
          取消
        </button>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
/**
 * 进度条弹窗组件 - 玻璃态设计
 */
import { computed } from 'vue';

const props = withDefaults(defineProps<{
  visible: boolean;
  title: string;
  progress: number;
  message: string;
  icon?: 'cover' | 'tts' | 'default';
  showCancel?: boolean;
}>(), {
  icon: 'default',
  showCancel: false
});

const emit = defineEmits<{
  'cancel': [];
  'close': [];
}>();

const iconClass = computed(() => {
  if (props.icon === 'cover') return 'fas fa-image';
  if (props.icon === 'tts') return 'fas fa-microphone';
  return 'fas fa-cog';
});

const handleCancel = () => {
  emit('cancel');
  emit('close');
};
</script>

<style scoped>
.progress-overlay {
  @apply fixed inset-0 z-[100] flex items-center justify-center;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(4px);
}

.progress-card {
  @apply w-[320px] p-6;
}

.progress-header {
  @apply flex items-center gap-3 mb-4;
}

.progress-icon {
  @apply w-10 h-10 flex items-center justify-center rounded-xl;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
  color: white;
}

.progress-title {
  @apply text-lg font-bold text-gray-800;
}

.progress-track {
  @apply h-3 rounded-full overflow-hidden mb-4;
  background: rgba(30, 58, 95, 0.1);
}

.progress-fill {
  @apply h-full rounded-full transition-all duration-300;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
}

.progress-info {
  @apply flex items-center justify-between text-sm mb-4;
}

.progress-percent {
  @apply font-bold text-gray-700;
}

.progress-message {
  @apply text-gray-500;
}

.cancel-btn {
  @apply w-full py-2 rounded-xl text-sm font-medium transition-all duration-300;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #6b7280;
}

.cancel-btn:hover {
  background: rgba(220, 38, 38, 0.08);
  border-color: rgba(220, 38, 38, 0.2);
  color: #dc2626;
}

/* 过渡动画 */
.scale-enter-active,
.scale-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.scale-enter-from,
.scale-leave-to {
  opacity: 0;
  transform: scale(0.9);
}
</style>