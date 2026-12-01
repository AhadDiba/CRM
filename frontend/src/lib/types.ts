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
}
