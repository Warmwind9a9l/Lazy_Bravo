<template>
  <div class="step-indicator">
    <div
      v-for="(step, index) in steps"
      :key="step.id"
      :class="['step', { active: currentStep === index, done: currentStep > index }]"
    >
      <div class="step-icon">
        <i v-if="currentStep > index" class="fas fa-check" />
        <span v-else>{{ index + 1 }}</span>
      </div>
      <span class="step-label">{{ step.label }}</span>
      <div v-if="index < steps.length - 1" class="step-line" />
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 步骤指示器 - 显示自动化流程进度
 */

defineProps<{
  currentStep: number; // 0-indexed
}>();

const steps = [
  { id: 'script', label: '文案' },
  { id: 'cover', label: '封面' },
  { id: 'tts', label: '配音' },
  { id: 'done', label: '完成' }
];
</script>

<style scoped>
.step-indicator {
  @apply flex items-center justify-between;
}
.step {
  @apply flex flex-col items-center relative flex-1;
}
.step-icon {
  @apply w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold
    bg-gray-200 text-gray-500 transition-all;
}
.step.active .step-icon {
  @apply bg-blue-500 text-white ring-4 ring-blue-100;
}
.step.done .step-icon {
  @apply bg-green-500 text-white;
}
.step-label {
  @apply text-[10px] text-gray-400 mt-1 font-medium;
}
.step.active .step-label {
  @apply text-blue-600 font-bold;
}
.step.done .step-label {
  @apply text-green-600;
}
.step-line {
  @apply absolute top-3 left-[60%] right-[-40%] h-0.5 bg-gray-200;
}
.step.done .step-line {
  @apply bg-green-400;
}
</style>