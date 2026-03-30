import axios from 'axios';
import { useToast } from 'vue-toastification';

const toast = useToast();

const api = axios.create({
  baseURL: 'http://localhost:5001',
  timeout: 10000,
});

// 统一错误处理
const handleApiError = (error) => {
  console.error('API调用失败:', error);
  const message = error.response?.data?.message || error.message || '网络错误，请稍后重试';
  toast.error(message);
  throw error;
};

// 项目相关API
export const projectApi = {
  // 获取所有项目
  getAllProjects: async () => {
    try {
      const response = await api.get('/api/projects');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // 创建项目
  createProject: async (data) => {
    try {
      const response = await api.post('/api/projects/create', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '创建失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // 获取项目详情
  getProjectDetail: async (id) => {
    try {
      const response = await api.get(`/api/projects/${id}`);
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // 删除项目
  deleteProject: async (id) => {
    try {
      const response = await api.delete(`/api/projects/${id}/delete`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '删除失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  // 打开项目文件夹
  openProjectFolder: async (id) => {
    try {
      const response = await api.get(`/api/projects/${id}/open_folder`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '打开文件夹失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};

// 任务相关API
export const taskApi = {
  // 更新任务状态
  updateTask: async (data) => {
    try {
      const response = await api.post('/api/tasks/update', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '更新任务失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};

// 文件相关API
export const fileApi = {
  // 获取文件内容
  getFileContent: async (projectId, filename) => {
    try {
      const response = await api.get(`/api/get_file_content?project_id=${projectId}&filename=${encodeURIComponent(filename)}`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '读取文件失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 保存文件内容
  saveFileContent: async (data) => {
    try {
      const response = await api.post('/api/save_content', data);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '保存文件失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};

// 标签相关API
export const tagApi = {
  // 获取所有标签
  getAllTags: async () => {
    try {
      const response = await api.get('/api/tags');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 创建标签
  createTag: async (name) => {
    try {
      const response = await api.post('/api/tags', { name });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '创建标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 删除标签
  deleteTag: async (id) => {
    try {
      const response = await api.delete(`/api/tags/${id}`);
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '删除标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 为项目添加标签
  addTagToProject: async (projectId, tagId) => {
    try {
      const response = await api.post(`/api/project/${projectId}/add_tag`, { tag_id: tagId });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '添加标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 从项目移除标签
  removeTagFromProject: async (projectId, tagId) => {
    try {
      const response = await api.post(`/api/project/${projectId}/remove_tag`, { tag_id: tagId });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '移除标签失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};

// 自动化任务API
export const autoApi = {
  // 生成封面
  generateCover: async (projectId) => {
    try {
      const response = await api.post('/api/generate_cover', {
        project_id: projectId
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成封面失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
  
  // 生成配音
  generateTTS: async (projectId) => {
    try {
      const response = await api.post('/api/generate_tts', {
        project_id: projectId
      });
      if (response.data.status !== 'success') {
        throw new Error(response.data.message || '生成配音失败');
      }
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },
};

export default api;