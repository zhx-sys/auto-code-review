import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 30000,
});

export function submitReview(formData) {
  return api.post("/review", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
}

export function submitReviewByText(code, language, filename) {
  const formData = new FormData();
  formData.append("code", code);
  if (language) formData.append("language", language);
  if (filename) formData.append("filename", filename);
  return api.post("/review", formData);
}

export function getReviewStatus(taskId) {
  return api.get(`/review/${taskId}`);
}

export function deleteReview(taskId) {
  return api.delete(`/review/${taskId}`);
}

export function getReports(params) {
  return api.get("/reports", { params });
}

export function downloadReport(taskId) {
  return api.get(`/reports/${taskId}`, { responseType: "blob" });
}
