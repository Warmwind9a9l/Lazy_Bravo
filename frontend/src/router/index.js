import { createRouter, createWebHistory } from 'vue-router';
import ProjectBoard from '../components/ProjectBoard.vue';
import ProjectDetail from '../components/ProjectDetail.vue';

const routes = [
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