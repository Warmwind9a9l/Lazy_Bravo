import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import ProjectBoard from '@/views/ProjectBoard.vue';
import ProjectDetail from '@/views/ProjectDetail.vue';
import Settings from '@/views/Settings.vue';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'ProjectBoard',
    component: ProjectBoard
  },
  {
    path: '/project/:id',
    name: 'ProjectDetail',
    component: ProjectDetail,
    props: true
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;