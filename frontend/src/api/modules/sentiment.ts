import apiClient from "@/api/client";
import type { SentimentBreakdownItem, SentimentSamplesResponse } from "@/types/api";

export async function getSentimentBrandsApi() {
  const { data } = await apiClient.get<SentimentBreakdownItem[]>("/sentiment/brands");
  return data;
}

export async function getSentimentCategoriesApi() {
  const { data } = await apiClient.get<SentimentBreakdownItem[]>("/sentiment/categories");
  return data;
}

export async function getSentimentEffectsApi() {
  const { data } = await apiClient.get<SentimentBreakdownItem[]>("/sentiment/effects");
  return data;
}

export async function getSentimentSamplesApi() {
  const { data } = await apiClient.get<SentimentSamplesResponse>("/sentiment/samples");
  return data;
}
