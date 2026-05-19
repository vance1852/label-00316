import { createRouter, createWebHistory } from "vue-router";

const routes = [
  {
    path: "/",
    name: "Home",
    component: () => import("@/pages/HomePage.vue"),
  },
  {
    path: "/tasks",
    name: "TaskManage",
    component: () => import("@/pages/TaskManage.vue"),
  },
  {
    path: "/tasks/:id",
    name: "TaskDetail",
    component: () => import("@/pages/TaskDetail.vue"),
  },
  {
    path: "/c/:code",
    name: "TaskUpload",
    component: () => import("@/pages/TaskUpload.vue"),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
