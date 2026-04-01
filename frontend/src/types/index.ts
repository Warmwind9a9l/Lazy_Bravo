/**
 * 核心类型定义 - 所有类型集中在一个文件便于查找
 */

// ============ 基础实体 ============

/** 任务 */
export interface Task {
  id: number;
  task_name: string;
  is_completed: number;  // 0: 未完成, 1: 已完成
}

/** 标签 */
export interface Tag {
  id: number;
  name: string;
}

/** 文件 */
export interface ProjectFile {
  id: string;
  file_name: string;
  file_type: string;
}

/** 文本文件 */
export interface TxtFile {
  id: string;
  file_name: string;
}

// ============ 项目相关 ============

/** 项目 */
export interface Project {
  id: string;
  main_title: string;
  sub_title: string;
  type: 'video' | 'photo';
  status: number;  // 0: 进行中, 1: 已完成
  display_date: string;
  tags: string[];
  tag_ids: number[];
  tasks: Task[];
}

/** 项目详情 API 响应 */
export interface ProjectDetail {
  project: Project;
  tasks: Task[];
  files: ProjectFile[];
  txt_files: TxtFile[];
}

/** 创建项目请求参数 */
export interface CreateProjectData {
  template: 'video' | 'photo';
  main_title: string;
  sub_title: string;
  tag_ids: number[];
}

// ============ API 相关 ============

/** 通用 API 响应 */
export interface ApiResponse<T = unknown> {
  status: 'success' | 'error';
  message?: string;
  data?: T;
}

/** 更新任务请求参数 */
export interface UpdateTaskData {
  id: number;
  completed: number;
}

/** 更新任务响应 */
export interface UpdateTaskResponse extends ApiResponse {
  project_status?: number;
}

/** 保存文件请求参数 */
export interface SaveFileData {
  project_id: string;
  file_id: string;
  content: string;
}

/** 文件内容响应 */
export interface FileContentResponse extends ApiResponse {
  content: string;
  douyin_title: string;
  douyin_tags: string;
  format: 'json' | 'text';
}

// ============ UI 相关 ============

/** 视图切换类型 */
export type ViewType = 'recent' | 'all' | 'finished';

// ============ 任务进度 ============

/** 任务进度状态 */
export type TaskStatus = 'pending' | 'processing' | 'completed' | 'failed';

/** 任务进度响应 */
export interface TaskProgress {
  task_id: string;
  progress: number;      // 0-100
  status: TaskStatus;
  message: string;
  result?: {
    success: boolean;
    message?: string;
    data?: unknown;
  };
}

// ============ TTS 相关 ============

/** TTS 任务状态 */
export type TtsStatus = 'not_started' | 'processing' | 'completed' | 'failed';

/** TTS 任务结果 */
export interface TtsResult {
  voice_duration: number;
  generate_time: number;
  audio_path: string;
}

/** TTS 状态响应 */
export interface TtsStatusResponse {
  status: TtsStatus;
  result?: TtsResult;
  error?: string;
}