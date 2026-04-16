"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { apiFetch } from "@/lib/api";
import type { UserProfile } from "@/lib/types";
import { useAuthStore } from "@/stores/auth-store";

const navigation = [
  { href: "/events", label: "Мероприятия" },
  { href: "/profile", label: "Профиль" },
];

export default function HeaderNav() {
  const { accessToken } = useAuthStore();
  const [isAdmin, setIsAdmin] = useState(false);

  useEffect(() => {
    let active = true;

    if (!accessToken) {
      setIsAdmin(false);
      return;
    }

    apiFetch<UserProfile>("/users/me", { token: accessToken })
      .then((profile) => {
        if (!active) return;
        setIsAdmin(profile.role === "admin");
      })
      .catch(() => {
        if (!active) return;
        setIsAdmin(false);
      });

    return () => {
      active = false;
    };
  }, [accessToken]);

  return (
    <nav className="flex items-center gap-4 text-sm font-medium text-text-secondary">
      {navigation.map((item) => (
        <Link key={item.href} href={item.href} className="transition-colors duration-200 hover:text-primary">
          {item.label}
        </Link>
      ))}
      {isAdmin ? (
        <Link href="/admin" className="transition-colors duration-200 hover:text-primary">
          Админ
        </Link>
      ) : null}
    </nav>
  );
}
