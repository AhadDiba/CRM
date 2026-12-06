export type Theme = "light" | "dark" | "system";

export interface DepartmentBrief {
  id: number;
  code: string;
  name: string;
}

export interface Me {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  theme: Theme;
  departments: DepartmentBrief[];
  permissions: Record<string, number[] | "all">;
  is_super_admin: boolean;
  last_login: string | null;
}

export interface UserRow {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  is_active: boolean;
  departments: DepartmentBrief[];
  is_super_admin: boolean;
  created_at: string;
  last_login: string | null;
}

export interface Department {
  id: number;
  code: string;
  name: string;
  description: string;
  is_active: boolean;
  sort_order: number;
  member_count: number;
  created_at: string;
}

export interface Member {
  id: number;
  username: string;
  full_name: string;
}

export interface Announcement {
  id: number;
  title: string;
  body: string;
  is_pinned: boolean;
  publish_at: string;
  expire_at: string | null;
  author_id: number;
  author_name: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuditEntry {
  id: number;
  action: string;
  action_label: string;
  actor_id: number | null;
  actor_username: string;
  actor_name: string;
  target_type: string;
  target_id: string;
  ip: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface ActivityEntry {
  id: number;
  action: string;
  action_label: string;
  actor_name: string;
  created_at: string;
}

export interface Dashboard {
  role: "admin" | "user";
  announcements: Announcement[];
  departments: Department[];
  stats?: {
    users_total: number;
    users_active: number;
    departments_total: number;
    announcements_active: number;
  };
  recent_activity?: AuditEntry[];
  tasks?: TaskSummary;
}

/* ------------------------------------------------------------------ تسک */

export type TaskStatus = "new" | "in_progress" | "done_by_user" | "approved" | "returned";
export type TaskPriority = "low" | "medium" | "high" | "urgent";
export type AssignmentType = "department" | "users";

export interface Person {
  id: number;
  full_name: string;
}

export interface Task {
  id: number;
  title: string;
  description: string;
  department: { id: number; name: string };
  assignment_type: AssignmentType;
  assignees: Person[];
  priority: TaskPriority;
  priority_label: string;
  status: TaskStatus;
  status_label: string;
  due_at: string | null;
  is_overdue: boolean;
  progress: number;
  created_by: Person;
  approved_by: Person | null;
  approved_at: string | null;
  report_count: number;
  attachment_count: number;
  last_report: { body: string; author_name: string; created_at: string } | null;
  created_at: string;
  updated_at: string;
}

export interface TaskDetail extends Task {
  permissions: {
    transitions: TaskStatus[];
    can_edit: boolean;
    can_archive: boolean;
    can_report: boolean;
    can_attach: boolean;
    can_update_progress: boolean;
  };
}

export interface TaskAttachment {
  id: number;
  report_id: number | null;
  original_name: string;
  mime: string;
  size: number;
  uploaded_by: Person;
  created_at: string;
  download_url: string;
}

export interface TaskReport {
  id: number;
  body: string;
  author: Person;
  created_at: string;
  attachments: TaskAttachment[];
}

export interface TaskHistoryEntry {
  id: number;
  from_status: TaskStatus | "";
  from_label: string;
  to_status: TaskStatus;
  to_label: string;
  changed_by: Person;
  note: string;
  created_at: string;
}

export interface Option<T extends string = string> {
  value: T;
  label: string;
}

export interface TaskMeta {
  statuses: Option<TaskStatus>[];
  priorities: Option<TaskPriority>[];
  assignment_types: Option<AssignmentType>[];
  max_upload_mb: number;
  allowed_extensions: string[];
}

export interface TaskSummary {
  by_status: Record<TaskStatus, number>;
  overdue: number;
  mine: Task[];
  mine_count: number;
  awaiting_approval?: Task[];
}

/* ------------------------------------------------------------------ گفتگو */

export interface ChatConversation {
  id: number;
  kind: "room" | "direct";
  title: string;
  other_user: { id: number; full_name: string; is_active: boolean } | null;
  member_count: number;
  unread: number;
  last_message: { body: string; sender_id: number } | null;
  last_message_at: string | null;
  can_manage: boolean;
}

export interface ChatMessage {
  id: number;
  conversation_id: number;
  sender: { id: number; full_name: string };
  body: string;
  created_at: string;
}

export interface ChatContact {
  id: number;
  full_name: string;
  username: string;
}

export interface ChatRoomDetail {
  conversation: ChatConversation;
  members: ChatContact[];
}

export interface ChatMessagesPage {
  results: ChatMessage[];
  has_more: boolean;
}
