export interface AuthUser {
  username: string;
  displayName: string;
}

export interface AuthLoginPayload {
  username: string;
  password: string;
}

export interface AuthLoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: AuthUser;
}

export interface AuthMeResponse {
  user: AuthUser;
}

export interface MetricCard {
  key: string;
  label: string;
  value: number;
  hint: string;
}

export interface DashboardOverview {
  metrics: MetricCard[];
  summary: {
    authors: number;
    tags: number;
    avgLikes: number;
    avgCollects: number;
    dateRange: {
      startDate: string | null;
      endDate: string | null;
    };
  };
}

export interface TrendPoint {
  statDate: string;
  noteCount: number;
  totalLikes: number;
  totalCollects: number;
  totalComments: number;
}

export interface DashboardTopItem {
  name: string;
  noteCount: number;
  commentCount: number;
  totalLikes: number;
  totalCollects: number;
  totalNoteComments: number;
}

export interface DashboardSentimentItem {
  label: string;
  value: number;
}

export interface CategoryStat {
  name: string;
  noteCount: number;
  totalLikes: number;
  totalCollects: number;
  avgComments: number;
}

export interface EffectStat {
  name: string;
  noteCount: number;
  totalLikes: number;
  totalCollects: number;
  totalComments: number;
}

export interface SkinItem {
  name: string;
  noteCount: number;
}

export interface SkinTypeResponse {
  skinTypes: SkinItem[];
  skinIssues: SkinItem[];
}

export interface TagStat {
  name: string;
  noteCount: number;
}

export interface HeatBrandItem extends DashboardTopItem {
  heatScore: number;
}

export interface HeatProductItem {
  name: string;
  noteCount: number;
  totalLikes: number;
  totalCollects: number;
  totalComments: number;
}

export interface HeatNoteTypeItem {
  name: string;
  noteCount: number;
  avgLikes: number;
  avgCollects: number;
  avgComments: number;
}

export interface HeatTimelineItem {
  statDate: string;
  heatScore: number;
  totalLikes: number;
  totalCollects: number;
  totalComments: number;
}

export interface SentimentBreakdownItem {
  name: string;
  positiveCount: number;
  neutralCount: number;
  negativeCount: number;
  totalCount: number;
}

export interface SentimentSampleItem {
  sentimentLabel: "positive" | "neutral" | "negative";
  comment_id: string;
  note_id: string;
  nickname: string;
  content: string;
  like_count_raw: string;
  upload_date: string;
}

export interface SentimentSamplesResponse {
  positive: SentimentSampleItem[];
  neutral: SentimentSampleItem[];
  negative: SentimentSampleItem[];
}

export interface OcrSummary {
  ocrNotes: number;
  enhancedNotes: number;
  coverageRate: number;
}

export interface TopicTimelineItem {
  statDate: string;
  topic: string;
  noteCount: number;
}

export interface NoteSampleItem {
  note_id: string;
  title: string;
  author_nickname: string;
  upload_date: string;
  note_type: string;
  liked_count: number;
  collected_count: number;
  comment_count: number;
  brand_name: string | null;
  category_name: string | null;
  trend_topic: string | null;
  keyword_summary: string | null;
  excerpt: string;
}

export interface CommentSampleItem {
  comment_id: string;
  note_id: string;
  nickname: string;
  upload_date: string;
  like_count_raw: string;
  sentimentLabel: "positive" | "neutral" | "negative";
  excerpt: string;
}

export interface NoteDetail {
  note_id: string;
  note_url: string;
  note_type: string;
  author_nickname: string;
  title: string | null;
  description: string | null;
  main_text: string;
  liked_count: number;
  collected_count: number;
  comment_count: number;
  upload_date: string | null;
  brand_name?: string | null;
  category_name?: string | null;
  product_name?: string | null;
  trend_topic?: string | null;
  sentiment_label?: string | null;
  keyword_summary?: string | null;
  effectTerms: string[];
  skinTypeTerms: string[];
  skinIssueTerms: string[];
  topicTerms: string[];
  latest_crawled_comment_count?: number;
  latest_comment_user_count?: number;
  earliest_comment_date?: string | null;
  latest_comment_date?: string | null;
}

export interface NoteCommentItem {
  comment_id: string;
  note_id: string;
  nickname: string;
  content: string;
  like_count_raw: string;
  upload_date: string;
  ip_location: string | null;
  sentimentLabel?: "positive" | "neutral" | "negative";
  sentimentScore?: number;
}

export interface NoteAnalysis {
  brandName: string | null;
  categoryName: string | null;
  productName: string | null;
  effectTerms: string[];
  skinTypeTerms: string[];
  skinIssueTerms: string[];
  topicTerms: string[];
  trendTopic: string | null;
  sentimentLabel: string | null;
  sentimentScore: number | null;
  ocrEnhanced: number;
  keywordSummary: string | null;
}

export interface SystemStatus {
  analysisReady: boolean;
  noteAnalysisCount: number;
  commentAnalysisCount: number;
  aggregateCount: number;
  latestJob: {
    job_type: string;
    status: string;
    finished_at: string | null;
  } | null;
}
