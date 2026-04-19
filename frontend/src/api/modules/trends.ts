import apiClient from "@/api/client";
import type { CommentSampleItem, NoteSampleItem, OcrSummary, TopicTimelineItem } from "@/types/api";

export async function getOcrSummaryApi() {
  const { data } = await apiClient.get<OcrSummary>("/trends/ocr-summary");
  return data;
}

export async function getTopicTimelineApi() {
  const { data } = await apiClient.get<TopicTimelineItem[]>("/trends/topic-timeline");
  return data;
}

export async function getTrendNoteSamplesApi() {
  const { data } = await apiClient.get<NoteSampleItem[]>("/trends/note-samples");
  return data;
}

export async function getTrendCommentSamplesApi() {
  const { data } = await apiClient.get<CommentSampleItem[]>("/trends/comment-samples");
  return data;
}
