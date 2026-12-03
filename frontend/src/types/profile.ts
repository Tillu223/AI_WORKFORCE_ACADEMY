export interface ProfileUpdate {
  full_name?: string;
  bio?: string;
  avatar_url?: string;
  department?: string;
}

export interface PasswordChangeRequest {
  current_password: string;
  new_password: string;
  confirm_password: string;
}

export interface ProfileStats {
  courses_enrolled: number;
  courses_completed: number;
  assignments_submitted: number;
  average_score: number;
}
