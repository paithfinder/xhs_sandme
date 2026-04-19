import apiClient from "@/api/client";
import type { DashboardOverview, DashboardSentimentItem, DashboardTopItem, TrendPoint } from "@/types/api";

export async function getDashboardOverviewApi() {
  const { data } = await apiClient.get<DashboardOverview>("/dashboard/overview");
  return data;
}

export async function getDashboardTrendApi() {
  const { data } = await apiClient.get<TrendPoint[]>("/dashboard/trend");
  return data;
}

export async function getDashboardTopBrandsApi() {
  const { data } = await apiClient.get<DashboardTopItem[]>("/dashboard/top-brands");
  return data;
}

export async function getDashboardTopCategoriesApi() {
  const { data } = await apiClient.get<DashboardTopItem[]>("/dashboard/top-categories");
  return data;
}

export async function getDashboardSentimentSummaryApi() {
  const { data } = await apiClient.get<DashboardSentimentItem[]>("/dashboard/sentiment-summary");
  return data;
}
