import { defineStore } from "pinia";
import { ref } from "vue";
import { getFileList, deleteFile as deleteFileApi } from "@/api/file";

export const useFileStore = defineStore("file", () => {
  const files = ref([]);
  const total = ref(0);
  const loading = ref(false);
  const currentPage = ref(1);
  const pageSize = ref(10);

  async function fetchFiles(page = 1) {
    loading.value = true;
    try {
      const res = await getFileList({
        page,
        page_size: pageSize.value,
      });
      files.value = res.data.items;
      total.value = res.data.total;
      currentPage.value = page;
    } catch (error) {
      console.error("Failed to fetch files:", error);
      throw error;
    } finally {
      loading.value = false;
    }
  }

  async function deleteFile(fileId) {
    try {
      await deleteFileApi(fileId);
      // Refresh current page
      await fetchFiles(currentPage.value);
    } catch (error) {
      console.error("Failed to delete file:", error);
      throw error;
    }
  }

  function addFile(file) {
    // Add to the beginning of the list
    files.value.unshift(file);
    total.value += 1;
  }

  return {
    files,
    total,
    loading,
    currentPage,
    pageSize,
    fetchFiles,
    deleteFile,
    addFile,
  };
});
