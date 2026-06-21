<template>
  <div class="history-list">
    <h2>历史报告</h2>

    <el-card class="filter-card">
      <el-form :inline="true">
        <el-form-item label="语言">
          <el-select v-model="filters.language" clearable placeholder="全部" @change="fetchList">
            <el-option label="Python" value="python" />
            <el-option label="JavaScript" value="javascript" />
            <el-option label="TypeScript" value="typescript" />
            <el-option label="其他" value="text" />
          </el-select>
        </el-form-item>
        <el-form-item label="最低分数">
          <el-input-number v-model="filters.min_score" :min="0" :max="100" @change="fetchList" />
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="filters.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始"
            end-placeholder="结束"
            value-format="YYYY-MM-DD"
            @change="onDateChange"
          />
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <el-table :data="items" stripe style="width:100%" @row-click="goDetail">
        <el-table-column prop="task_id" label="Task ID" width="140" />
        <el-table-column label="语言" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.language }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="评分" width="120">
          <template #default="{ row }">
            <span :style="{ color: scoreColor(row.score), fontWeight:'bold', fontSize:'18px' }">
              {{ row.score }}
            </span>
            <span style="color:#999"> / 100</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="提交时间" width="200" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" text type="danger" @click.stop="deleteItem(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="fetchList"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getReports, deleteReview } from "../api";
import { ElMessage, ElMessageBox } from "element-plus";

const router = useRouter();
const items = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(20);

const filters = ref({
  language: "",
  min_score: null,
  dateRange: null,
});

function scoreColor(s) {
  if (s >= 80) return "#67c23a";
  if (s >= 60) return "#e6a23c";
  return "#f56c6c";
}

async function fetchList() {
  const params = {
    page: currentPage.value,
    page_size: pageSize.value,
  };
  if (filters.value.language) params.language = filters.value.language;
  if (filters.value.min_score != null) params.min_score = filters.value.min_score;
  if (filters.value.dateRange) {
    params.date_from = filters.value.dateRange[0];
    params.date_to = filters.value.dateRange[1];
  }
  const res = await getReports(params);
  items.value = res.data.items;
  total.value = res.data.total;
}

function onDateChange() {
  currentPage.value = 1;
  fetchList();
}

function goDetail(row) {
  router.push(`/report/${row.task_id}`);
}

async function deleteItem(row) {
  try {
    await ElMessageBox.confirm(`确定删除 Task ${row.task_id} 及其报告？`, "确认删除", {
      type: "warning",
    });
    await deleteReview(row.task_id);
    ElMessage.success("已删除");
    fetchList();
  } catch {}
}

onMounted(fetchList);
</script>

<style scoped>
.history-list h2 {
  margin-bottom: 16px;
}
.filter-card {
  margin-bottom: 16px;
}
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: center;
}
</style>
