import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  getTaskList,
  createTask,
  getTaskDetail,
  updateTask,
  deleteTask,
  getTaskByCode,
  getTaskFiles,
  closeTask,
  reopenTask
} from '@/api/file'

export const useTaskStore = defineStore('task', () => {
  const tasks = ref([])
  const currentTask = ref(null)
  const taskFiles = ref([])
  const loading = ref(false)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(10)
  const fileTotal = ref(0)
  const filePage = ref(1)
  const filePageSize = ref(10)

  async function fetchTasks(pageNum = 1, size = 10) {
    loading.value = true
    try {
      const res = await getTaskList({ page: pageNum, page_size: size })
      tasks.value = res.data.items
      total.value = res.data.total
      page.value = pageNum
      pageSize.value = size
    } finally {
      loading.value = false
    }
  }

  async function fetchTaskDetail(taskId) {
    loading.value = true
    try {
      const res = await getTaskDetail(taskId)
      currentTask.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function fetchTaskByCode(taskCode) {
    loading.value = true
    try {
      const res = await getTaskByCode(taskCode)
      currentTask.value = res.data
      return res.data
    } finally {
      loading.value = false
    }
  }

  async function createNewTask(data) {
    const res = await createTask(data)
    return res.data
  }

  async function updateTaskData(taskId, data) {
    const res = await updateTask(taskId, data)
    return res.data
  }

  async function deleteTaskById(taskId) {
    await deleteTask(taskId)
  }

  async function closeTaskById(taskId) {
    const res = await closeTask(taskId)
    return res.data
  }

  async function reopenTaskById(taskId) {
    const res = await reopenTask(taskId)
    return res.data
  }

  async function fetchTaskFiles(taskId, pageNum = 1, size = 10) {
    loading.value = true
    try {
      const res = await getTaskFiles(taskId, { page: pageNum, page_size: size })
      taskFiles.value = res.data.items
      fileTotal.value = res.data.total
      filePage.value = pageNum
      filePageSize.value = size
    } finally {
      loading.value = false
    }
  }

  function addFile(file) {
    taskFiles.value.unshift(file)
    fileTotal.value++
  }

  function clearCurrentTask() {
    currentTask.value = null
    taskFiles.value = []
    fileTotal.value = 0
  }

  return {
    tasks,
    currentTask,
    taskFiles,
    loading,
    total,
    page,
    pageSize,
    fileTotal,
    filePage,
    filePageSize,
    fetchTasks,
    fetchTaskDetail,
    fetchTaskByCode,
    createNewTask,
    updateTaskData,
    deleteTaskById,
    closeTaskById,
    reopenTaskById,
    fetchTaskFiles,
    addFile,
    clearCurrentTask
  }
})
