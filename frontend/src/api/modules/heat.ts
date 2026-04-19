import apiClient from "@/api/client";
import type { HeatBrandItem, HeatNoteTypeItem, HeatProductItem, HeatTimelineItem } from "@/types/api";

export async function getHeatBrandsApi() {
  const { data } = await apiClient.get<HeatBrandItem[]>("/heat/brands");
  return data;
}

export async function getHeatProductsApi() {
  const { data } = await apiClient.get<HeatProductItem[]>("/heat/products");
  return data;
}

export async function getHeatNoteTypesApi() {
  const { data } = await apiClient.get<HeatNoteTypeItem[]>("/heat/note-types");
  return data;
}

export async function getHeatTimelineApi() {
  const { data } = await apiClient.get<HeatTimelineItem[]>("/heat/timeline");
  return data;
}
