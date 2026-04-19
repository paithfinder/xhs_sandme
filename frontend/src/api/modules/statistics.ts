import apiClient from "@/api/client";
import type { CategoryStat, EffectStat, SkinTypeResponse, TagStat } from "@/types/api";

export async function getCategoryStatsApi() {
  const { data } = await apiClient.get<CategoryStat[]>("/statistics/categories");
  return data;
}

export async function getEffectStatsApi() {
  const { data } = await apiClient.get<EffectStat[]>("/statistics/effects");
  return data;
}

export async function getSkinStatsApi() {
  const { data } = await apiClient.get<SkinTypeResponse>("/statistics/skin-types");
  return data;
}

export async function getTagStatsApi() {
  const { data } = await apiClient.get<TagStat[]>("/statistics/tags");
  return data;
}
