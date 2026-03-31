<template>
  <div v-if="visible" class="lightbox" @click="$emit('close')">
    <button class="close-btn"><i class="fas fa-times" /></button>
    <img :src="imageUrl" class="lightbox-img" @click.stop>
  </div>
</template>

<script setup lang="ts">
/**
 * 图片大图预览组件
 */
defineProps<{
  visible: boolean;
  imageUrl: string;
}>();

defineEmits<{ close: [] }>();
</script>

<style scoped>
.lightbox {
  @apply fixed inset-0 bg-black/90 z-[100] flex items-center justify-center p-4 cursor-zoom-out;
}
.close-btn {
  @apply absolute top-6 right-6 text-white text-3xl hover:text-gray-300 transition;
}
.lightbox-img {
  @apply max-w-full max-h-full rounded-lg shadow-2xl;
}
</style>