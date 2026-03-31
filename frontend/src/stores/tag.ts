import { defineStore } from 'pinia';
import type { Tag } from '@/types';
import { tagApi } from '@/api';

export const useTagStore = defineStore('tag', {
  state: () => ({
    tags: [] as Tag[],
    loaded: false
  }),

  getters: {
    tagNames: (state) => state.tags.map(t => t.name),
  },

  actions: {
    async loadTags() {
      if (this.loaded) return;
      this.tags = await tagApi.getAllTags();
      this.loaded = true;
    },

    async createTag(name: string) {
      await tagApi.createTag(name);
      await this.refreshTags();
    },

    async deleteTag(id: number) {
      await tagApi.deleteTag(id);
      await this.refreshTags();
    },

    async refreshTags() {
      this.tags = await tagApi.getAllTags();
      this.loaded = true;
    },

    resetLoaded() {
      this.loaded = false;
    }
  }
});