<template>
  <div class="report-detail" v-if="report">
    <div class="report-header">
      <el-button @click="$router.back()" text>← 返回</el-button>
      <span class="task-id">Task: {{ taskId }}</span>
    </div>

    <!-- 总分面板 -->
    <div class="score-panel">
      <div class="score-circle" :style="{ borderColor: scoreColor }">
        <span class="score-num">{{ report.score }}</span>
        <span class="score-label">/ 100</span>
      </div>
      <div class="score-info">
        <p>语言：{{ report.language }}</p>
        <p v-if="report.created_at">时间：{{ report.created_at }}</p>
      </div>
    </div>

    <!-- 雷达图 -->
    <el-card class="chart-card">
      <v-chart :option="radarOption" style="height:340px" />
      <div class="dim-scores">
        <span v-for="(d, key) in dims" :key="key" class="dim-item">
          {{ dimLabels[key] }}：{{ d.score }}/25
          <el-tag v-if="d.skipped" type="info" size="small">跳过</el-tag>
        </span>
      </div>
    </el-card>

    <!-- 问题列表 -->
    <el-card v-for="dimKey in dimOrder" :key="dimKey" class="issue-card">
      <template #header>
        <span class="dim-title">{{ dimLabels[dimKey] }}（{{ dims[dimKey]?.issues?.length || 0 }} 个问题）</span>
      </template>

      <div v-if="!dims[dimKey]?.issues?.length" class="no-issue">
        <el-icon><CircleCheck /></el-icon> 未发现问题
      </div>

      <div v-for="(issue, idx) in dims[dimKey]?.issues" :key="idx" class="issue-item">
        <div class="issue-head">
          <el-tag :type="severityTag(issue.severity)" size="small">{{ issue.severity }}</el-tag>
          <span class="issue-rule">{{ issue.rule_id }}</span>
          <span class="issue-loc" v-if="issue.line_number">
            第 {{ issue.line_number }} 行
          </span>
        </div>
        <p class="issue-msg">{{ issue.message }}</p>
        <p v-if="issue.suggestion" class="issue-sug">建议：{{ issue.suggestion }}</p>
      </div>
    </el-card>

    <!-- 导出 -->
    <div class="export-bar">
      <el-button @click="exportReport('markdown')">导出 Markdown</el-button>
    </div>
  </div>

  <div v-else class="loading">
    <el-icon class="is-loading"><Loading /></el-icon> 加载中...
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute } from "vue-router";
import VChart from "vue-echarts";
import { getReviewStatus, downloadReport } from "../api";

const props = defineProps({ taskId: String });
const route = useRoute();
const taskId = computed(() => props.taskId || route.params.taskId);

const report = ref(null);
const dims = computed(() => report.value?.dimensions || {});

const dimLabels = {
  style: "代码风格",
  quality: "代码质量",
  security: "安全性",
  maintainability: "可维护性",
};

const dimOrder = ["style", "quality", "security", "maintainability"];

const scoreColor = computed(() => {
  const s = report.value?.score || 0;
  if (s >= 80) return "#67c23a";
  if (s >= 60) return "#e6a23c";
  return "#f56c6c";
});

const radarOption = computed(() => {
  const data = dimOrder.map((k) => (dims.value[k]?.skipped ? 0 : dims.value[k]?.score || 0));
  return {
    radar: {
      indicator: dimOrder.map((k) => ({ name: dimLabels[k], max: 25 })),
      center: ["50%", "55%"],
      radius: "65%",
    },
    series: [
      {
        type: "radar",
        data: [{ value: data, name: "评分" }],
        areaStyle: { color: "rgba(64,158,255,0.2)" },
        lineStyle: { color: "#409eff" },
        itemStyle: { color: "#409eff" },
      },
    ],
  };
});

function severityTag(sev) {
  return sev === "critical" ? "danger" : sev === "warning" ? "warning" : "info";
}

async function exportReport() {
  const res = await downloadReport(taskId.value);
  const url = URL.createObjectURL(new Blob([res.data]));
  const a = document.createElement("a");
  a.href = url;
  a.download = `review-${taskId.value}.md`;
  a.click();
  URL.revokeObjectURL(url);
}

onMounted(async () => {
  const res = await getReviewStatus(taskId.value);
  report.value = res.data;
});
</script>

<style scoped>
.report-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}
.task-id {
  color: #999;
  font-size: 13px;
}
.score-panel {
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 24px;
  background: #fff;
  border-radius: 8px;
  margin-bottom: 16px;
}
.score-circle {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  border: 6px solid #67c23a;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
.score-num {
  font-size: 32px;
  font-weight: 700;
}
.score-label {
  font-size: 13px;
  color: #999;
}
.chart-card {
  margin-bottom: 16px;
}
.dim-scores {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 8px;
  flex-wrap: wrap;
}
.dim-item {
  font-size: 14px;
  color: #666;
}
.issue-card {
  margin-bottom: 16px;
}
.no-issue {
  color: #67c23a;
  display: flex;
  align-items: center;
  gap: 6px;
}
.issue-item {
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}
.issue-item:last-child {
  border-bottom: none;
}
.issue-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}
.issue-rule {
  font-family: monospace;
  font-size: 13px;
  color: #999;
}
.issue-loc {
  font-size: 12px;
  color: #999;
  margin-left: auto;
}
.issue-msg {
  font-size: 14px;
  color: #333;
}
.issue-sug {
  font-size: 13px;
  color: #409eff;
  margin-top: 2px;
}
.export-bar {
  text-align: center;
  padding: 16px 0;
}
.loading {
  text-align: center;
  padding: 60px;
  color: #999;
}
</style>
