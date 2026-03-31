<template>
  <div v-if="visible" class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" @click.self="cancel">
    <div class="bg-white rounded-xl shadow-xl max-w-md w-full p-6">
      <h3 class="text-lg font-bold text-gray-900 mb-2">{{ title }}</h3>
      <p class="text-sm text-gray-600 mb-6 whitespace-pre-line">{{ message }}</p>
      <div class="flex justify-end gap-3">
        <button class="px-4 py-2 text-sm text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200" @click="cancel">
          取消
        </button>
        <button class="px-4 py-2 text-sm text-white bg-red-600 rounded-lg hover:bg-red-700" @click="confirm">
          确认
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * 确认对话框 - 替代原生 confirm()
 */
import { computed } from 'vue';
import { useUIStore } from '@/stores';

const uiStore = useUIStore();

const visible = computed(() => uiStore.confirmDialog.visible);
const title = computed(() => uiStore.confirmDialog.title);
const message = computed(() => uiStore.confirmDialog.message);

const confirm = () => uiStore.confirm();
const cancel = () => uiStore.cancel();
</script>