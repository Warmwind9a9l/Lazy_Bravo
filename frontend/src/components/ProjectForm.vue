<template>
  <Card class="mb-6">
    <div class="flex flex-wrap gap-3 mb-4">
      <input
        v-model="mainTitle"
        type="text"
        placeholder="项目主标题..."
        class="flex-1 bg-gray-50 px-4 py-2 rounded-lg border outline-none focus:border-blue-400 min-w-[200px]"
      >
      <input
        v-model="subTitle"
        type="text"
        placeholder="项目副标题..."
        class="flex-1 bg-gray-50 px-4 py-2 rounded-lg border outline-none focus:border-blue-400 min-w-[150px]"
      >
      <div class="flex gap-2 w-full md:w-auto">
        <Button variant="primary" @click="create('video')">+ 视频</Button>
        <Button variant="secondary" @click="create('photo')">+ 照片</Button>
      </div>
    </div>
    <slot name="tag-selector" />
  </Card>
</template>

<script setup lang="ts">
/**
 * 新建项目表单
 */
import { ref } from 'vue';
import Button from './common/Button.vue';
import Card from './common/Card.vue';

const emit = defineEmits<{
  create: [data: { type: 'video' | 'photo'; mainTitle: string; subTitle: string }];
}>();

const mainTitle = ref('');
const subTitle = ref('');

const create = (type: 'video' | 'photo') => {
  if (!mainTitle.value) return;
  emit('create', { type, mainTitle: mainTitle.value, subTitle: subTitle.value });
  mainTitle.value = '';
  subTitle.value = '';
};
</script>