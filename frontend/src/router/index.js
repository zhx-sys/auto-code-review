import { createRouter, createWebHistory } from "vue-router";
import ReviewSubmit from "../views/ReviewSubmit.vue";
import ReportDetail from "../views/ReportDetail.vue";
import HistoryList from "../views/HistoryList.vue";

const routes = [
  { path: "/", component: ReviewSubmit },
  { path: "/report/:taskId", component: ReportDetail, props: true },
  { path: "/history", component: HistoryList },
];

export default createRouter({
  history: createWebHistory(),
  routes,
});
