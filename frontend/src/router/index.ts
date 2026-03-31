import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import ProjectBoard from '@/views/ProjectBoard.vue';
import ProjectDetail from '@/views/ProjectDetail.vue';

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
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;