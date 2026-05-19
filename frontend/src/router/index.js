import { createRouter, createWebHistory } from "vue-router";

const HomeView = () => import("@/views/HomeView.vue");
const TasksView = () => import("@/views/TasksView.vue");
const TaskDetailView = () => import("@/views/TaskDetailView.vue");
const TaskPublicView = () => import("@/views/TaskPublicView.vue");

const routes = [
  { path: "/", name: "home", component: HomeView },
  { path: "/tasks", name: "tasks", component: TasksView },
  { path: "/tasks/:id", name: "task-detail", component: TaskDetailView },
  { path: "/c/:code", name: "task-public", component: TaskPublicView },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
