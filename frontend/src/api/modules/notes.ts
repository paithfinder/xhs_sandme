import apiClient from "@/api/client";
import type { NoteAnalysis, NoteCommentItem, NoteDetail } from "@/types/api";

export async function getNoteDetailApi(noteId: string) {
  const { data } = await apiClient.get<NoteDetail>(`/notes/${noteId}`);
  return data;
}

export async function getNoteCommentsApi(noteId: string) {
  const { data } = await apiClient.get<NoteCommentItem[]>(`/notes/${noteId}/comments`);
  return data;
}

export async function getNoteAnalysisApi(noteId: string) {
  const { data } = await apiClient.get<NoteAnalysis>(`/notes/${noteId}/analysis`);
  return data;
}
