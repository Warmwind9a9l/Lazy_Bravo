import { defineStore } from 'pinia';
import type { Project, ProjectDetail, CreateProjectData } from '@/types';
import { projectApi } from '@/api';

export const useProjectStore = defineStore('project', {
  state: () => ({
    projects: [] as Project[],
    currentProject: null as ProjectDetail | null,
    loaded: false,
    loading: false
  }),

  getters: {
    activeProjects: (state) => state.projects.filter(p => p.status === 0),
    finishedProjects: (state) => state.projects.filter(p => p.status === 1),
    getProjectById: (state) => (id: string) => state.projects.find(p => p.id === id),
  },

  actions: {
    async loadProjects() {
      if (this.loaded) return;
      this.loading = true;
      try {
        this.projects = await projectApi.getAllProjects();
        this.loaded = true;
      } finally {
        this.loading = false;
      }
    },

    async createProject(data: CreateProjectData) {
      await projectApi.createProject(data);
      await this.refreshProjects();
    },

    async deleteProject(id: string) {
      await projectApi.deleteProject(id);
      this.projects = this.projects.filter(p => p.id !== id);
    },

    async loadProjectDetail(id: string) {
      this.currentProject = await projectApi.getProjectDetail(id);
    },

    async openProjectFolder(id: string) {
      await projectApi.openProjectFolder(id);
    },

    async refreshProjects() {
      this.projects = await projectApi.getAllProjects();
      this.loaded = true;
    },

    updateProjectStatus(id: string, status: number) {
      const project = this.projects.find(p => p.id === id);
      if (project) {
        project.status = status;
      }
    },

    resetLoaded() {
      this.loaded = false;
    },

    clearCurrentProject() {
      this.currentProject = null;
    }
  }
});