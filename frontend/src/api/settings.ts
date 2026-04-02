import client, { handleApiError } from './client';

export interface Settings {
  root_path: string;
  db_path: string;
}

export interface SettingsResponse {
  root_path: string;
  db_path: string;
}

export interface UpdateSettingsResponse {
  status: string;
  root_path: string;
  db_path: string;
}

export const settingsApi = {
  getSettings: async (): Promise<SettingsResponse> => {
    try {
      const response = await client.get<SettingsResponse>('/api/settings');
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  },

  updateSettings: async (settings: Settings): Promise<UpdateSettingsResponse> => {
    try {
      const response = await client.post<UpdateSettingsResponse>('/api/settings', settings);
      return response.data;
    } catch (error) {
      return handleApiError(error);
    }
  }
};