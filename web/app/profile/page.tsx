"use client";

import { useEffect, useState } from "react";

import AuthPanel from "@/components/AuthPanel";
import Card from "@/components/ui/Card";
import { apiFetch } from "@/lib/api";
import type { Event, Paginated, UserProfile } from "@/lib/types";
import { useAuthStore } from "@/stores/auth-store";

export default function ProfilePage() {
  const { accessToken } = useAuthStore();
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [freeReset, setFreeReset] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!accessToken) {
      setProfile(null);
      setError(null);
      setFreeReset(null);
      return;
    }

    const load = async () => {
      try {
        setError(null);
        const me = await apiFetch<UserProfile>("/users/me", { token: accessToken });
        setProfile(me);

        const events = await apiFetch<Paginated<Event>>("/events", { token: accessToken });
        const active = events.items.find((event) => event.status === "active") ?? events.items[0];
        if (active) {
          const stats = await apiFetch<{
            free_votes_next_available_at: string | null;
          }>(`/users/me/stats?event_id=${active.id}`, { token: accessToken });
          setFreeReset(stats.free_votes_next_available_at);
        } else {
          setFreeReset(null);
        }
      } catch {
        setError("Не удалось загрузить профиль.");
      }
    };

    void load();
  }, [accessToken]);

  return (
    <div className="space-y-6">
      <section className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div>
          <p className="eyebrow">Профиль</p>
          <h1 className="page-title mt-3">Ваш аккаунт</h1>
          <p className="page-copy mt-3 max-w-xl">
            Управляйте доступом, балансом голосов и историей активности.
          </p>
        </div>
        <AuthPanel />
      </section>

      {error ? <Card className="p-4 text-sm text-text-secondary">{error}</Card> : null}

      <section className="grid gap-4 md:grid-cols-3">
        <Card className="p-5">
          <p className="text-sm text-text-secondary">Баланс платных голосов</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{profile?.paid_vote_balance ?? 0}</p>
        </Card>
        <Card className="p-5">
          <p className="text-sm text-text-secondary">Бесплатные голоса</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{profile?.free_vote_balance ?? "—"}</p>
          {freeReset ? (
            <p className="text-xs text-text-secondary">
              Следующее начисление: {new Date(freeReset).toLocaleString("ru-RU")}
            </p>
          ) : null}
        </Card>
        <Card className="p-5">
          <p className="text-sm text-text-secondary">Номер телефона</p>
          <p className="mt-2 text-xl font-semibold text-text-primary">{profile?.phone ?? "—"}</p>
        </Card>
      </section>

      <Card className="p-5">
        <p className="text-sm text-text-secondary">Статус</p>
        <p className="mt-2 text-xl font-semibold text-text-primary">
          {profile?.is_verified ? "Подтверждён" : "Не подтверждён"}
        </p>
      </Card>
    </div>
  );
}
