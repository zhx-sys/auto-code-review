<template>
  <div class="review-submit">
    <h2>提交代码 Review</h2>

    <el-card class="upload-card">
      <el-tabs v-model="inputMode">
        <el-tab-pane label="上传文件" name="file">
          <el-upload
            ref="uploadRef"
            drag
            :auto-upload="false"
            :limit="1"
            :on-change="onFileChange"
            accept=".py,.js,.ts,.jsx,.tsx,.txt,.java,.go,.cpp,.c,.rb,.php"
          >
            <div class="upload-area">
              <p>将文件拖到此处，或点击选择</p>
              <p class="hint">支持 .py .js .ts .jsx .tsx .txt 等</p>
            </div>
          </el-upload>
        </el-tab-pane>
        <el-tab-pane label="粘贴代码" name="text">
          <el-input
            v-model="codeText"
            type="textarea"
            :rows="14"
            placeholder="在此粘贴代码..."
          />
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-card class="options-card">
      <el-form :inline="true">
        <el-form-item label="语言">
          <el-select v-model="language" placeholder="自动识别" clearable style="width:140px">
            <el-option label="自动识别" value="" />
            <el-option label="Python" value="python" />
            <el-option label="JavaScript" value="javascript" />
            <el-option label="TypeScript" value="typescript" />
            <el-option label="其他文本" value="text" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <div class="action-bar">
      <el-button
        type="primary"
        size="large"
        :loading="submitting"
        :disabled="!canSubmit"
        @click="submit"
      >
        {{ submitting ? "提交中..." : "开始 Review" }}
      </el-button>
    </div>

    <el-card v-if="taskId" class="status-card">
      <template #header>任务 {{ taskId }}</template>
      <el-steps :active="statusStep" align-center>
        <el-step title="已提交" />
        <el-step title="扫描中" />
        <el-step title="完成" />
      </el-steps>

      <div v-if="status === 'completed'" style="margin-top:16px;text-align:center">
        <el-button type="success" @click="$router.push(`/report/${taskId}`)">
          查看 Review 报告
        </el-button>
      </div>
      <div v-else-if="status === 'failed'" style="margin-top:16px;text-align:center;color:#f56c6c">
        扫描失败：{{ errorMessage }}
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { submitReviewByText, submitReview, getReviewStatus } from "../api";

const inputMode = ref("file");
const codeText = ref("");
const selectedFile = ref(null);
const language = ref("");
const submitting = ref(false);
const taskId = ref(null);
const status = ref("");
const errorMessage = ref("");

const canSubmit = computed(() => {
  if (inputMode.value === "file") return !!selectedFile.value;
  return codeText.value.trim().length > 0;
});

const statusStep = computed(() => {
  if (status.value === "completed" || status.value === "failed") return 2;
  if (status.value === "scanning") return 1;
  return 0;
});

function onFileChange(file) {
  selectedFile.value = file.raw;
}

async function submit() {
  submitting.value = true;
  status.value = "";
  taskId.value = null;

  try {
    let res;
    if (inputMode.value === "file") {
      const formData = new FormData();
      formData.append("file", selectedFile.value);
      if (language.value) formData.append("language", language.value);
      res = await submitReview(formData);
    } else {
      res = await submitReviewByText(codeText.value, language.value || null);
    }
    taskId.value = res.data.task_id;
    status.value = "pending";
    pollStatus();
  } catch (e) {
    errorMessage.value = e.response?.data?.detail || e.message;
    status.value = "failed";
    submitting.value = false;
  }
}

async function pollStatus() {
  const id = taskId.value;
  if (!id) return;

  try {
    const res = await getReviewStatus(id);
    status.value = res.data.status;
    if (res.data.status === "completed" || res.data.status === "failed") {
      errorMessage.value = res.data.error_message || "";
      submitting.value = false;
      return;
    }
  } catch (e) {
    errorMessage.value = e.message;
    status.value = "failed";
    submitting.value = false;
    return;
  }

  setTimeout(pollStatus, 2000);
}
</script>

<style scoped>
.review-submit h2 {
  margin-bottom: 20px;
}
.upload-card,
.options-card,
.status-card {
  margin-bottom: 16px;
}
.upload-area {
  padding: 30px 0;
}
.hint {
  color: #999;
  font-size: 13px;
  margin-top: 8px;
}
.action-bar {
  text-align: center;
  margin-bottom: 16px;
}
</style>
