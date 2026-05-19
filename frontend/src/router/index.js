import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue')
  },
  {
    path: '/tasks',
    name: 'TaskList',
    component: () => import('@/views/TaskList.vue')
  },
  {
    path: '/tasks/:id',
    name: 'TaskDetail',
    component: () => import('@/views/TaskDetail.vue')
  },
  {
    path: '/c/:taskCode',
    name: 'TaskUpload',
    component: () => import('@/views/TaskUpload.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
