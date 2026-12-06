export interface WorkspaceSummary {
  id: string;
  initials: string;
  name: string;
  roleLabel: string;
}

export interface UserProfile {
  id: string;
  name: string;
  title: string;
  email: string;
  avatarUrl: string;
}

export interface ActivityFeedItem {
  id: string;
  type: 'trend' | 'draft' | 'approved' | 'published';
  title: string;
  highlight: string;
  subtitle: string;
}
