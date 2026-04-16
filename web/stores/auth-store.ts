"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

type AuthState = {
  accessToken: string | null;
  refreshToken: string | null;
  phone: string | null;
  setSession: (session: {
    accessToken: string;
    refreshToken: string;
    phone: string;
  }) => void;
  clearSession: () => void;
};

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      phone: null,
      setSession: (session) => set(session),
      clearSession: () => set({ accessToken: null, refreshToken: null, phone: null }),
    }),
    { name: "auth-session" },
  ),
);
