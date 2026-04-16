export type EventStatus = "draft" | "active" | "finished" | "archived";

export type Event = {
  id: string;
  title: string;
  description: string;
  status: EventStatus;
  start_at: string;
  end_at: string;
  branding: Record<string, unknown>;
};

export type EventDetail = Event & {
  nominations: Array<{
    id: string;
    event_id: string;
    title: string;
    description: string;
    created_at: string;
  }>;
  voting_rules: {
    id: string;
    event_id: string;
    free_votes_per_period: number;
    free_vote_period_hours: number;
    max_free_votes_per_user: number;
    paid_vote_price: number;
    paid_vote_weight: number;
  } | null;
};

export type Participant = {
  id: string;
  event_id: string;
  nomination_id: string | null;
  name: string;
  description: string;
  photo_url: string | null;
  video_url: string | null;
  free_votes: number;
  paid_votes: number;
  total_votes: number;
};

export type Paginated<T> = {
  items: T[];
  page: number;
  page_size: number;
  total: number;
};

export type VoteResult = {
  participant_id: string;
  total_votes: number;
  free_votes: number;
  paid_votes: number;
  vote_type: "free" | "paid";
  weight: number;
  created_at: string;
};

export type UserProfile = {
  id: string;
  phone: string;
  role: string;
  is_verified: boolean;
  free_vote_balance: number;
  paid_vote_balance: number;
  created_at: string;
  last_login_at: string | null;
};

export type Payment = {
  id: string;
  status: string;
  amount: number;
  currency: string;
  votes_purchased: number;
  external_payment_id: string;
  confirmed_at: string | null;
};
