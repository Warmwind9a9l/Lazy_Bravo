import client, { handleApiError } from './client';
import type { Project, ProjectDetail, CreateProjectData, ApiResponse } from '@/types';

export const projectApi = {
  /** 获取所有项目 */
  getAllProjects: async (): Promise<Project[]> => {
    try {
      const response = await client.get<Project[]>('/api/projects');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 创建项目 */
  createProject: async (data: CreateProjectData): Promise<ApiResponse> => {
    try {
      const response = await client.post<ApiResponse>('/api/projects/create', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '创建失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 获取项目详情 */
  getProjectDetail: async (id: string): Promise<ProjectDetail> => {
    try {
      const response = await client.get<ProjectDetail>(`/api/projects/${id}`);
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 删除项目 */
  deleteProject: async (id: string): Promise<ApiResponse> => {
    try {
      const response = await client.delete<ApiResponse>(`/api/projects/${id}/delete`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '删除失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  /** 打开项目文件夹 */
  openProjectFolder: async (id: string): Promise<ApiResponse> => {
    try {
      const response = await client.get<ApiResponse>(`/api/projects/${id}/open_folder`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '打开文件夹失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};