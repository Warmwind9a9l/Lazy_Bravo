<template>
  <button :class="buttonClass" :disabled="disabled" @click="$emit('click')">
    <slot />
  </button>
</template>

<script setup lang="ts">
/**
 * 通用按钮组件
 * variant: primary(主要) | secondary(次要) | sm(小号) | tag(标签样式)
 */
import { computed } from 'vue';

type ButtonVariant = 'primary' | 'secondary' | 'sm' | 'tag';

const props = withDefaults(defineProps<{
  variant?: ButtonVariant;
  disabled?: boolean;
}>(), {
  variant: 'primary',
  disabled: false
});

defineEmits<{ click: [] }>();

const buttonClass = computed(() => {
  const base = 'transition-colors font-medium';
  const variants: Record<ButtonVariant, string> = {
    primary: 'px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 shadow-sm',
    secondary: 'text-xs bg-gray-100 hover:bg-gray-200 px-2 py-1 rounded text-gray-600',
    sm: 'text-xs bg-gray-100 hover:bg-gray-200 px-3 py-1.5 rounded-md text-gray-600',
    tag: 'text-xs bg-blue-50 px-3 py-2 rounded-lg border border-blue-100 w-full justify-center text-blue-600 hover:text-blue-800 font-bold flex items-center gap-2'
  };
  return [base, variants[props.variant]];
});
</script>