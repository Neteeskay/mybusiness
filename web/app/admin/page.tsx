"use client";

import { useEffect, useState } from "react";

import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import { apiFetch } from "@/lib/api";
import { eventStatusLabels, eventStatusOptions } from "@/lib/status";
import type { Event, Paginated, Participant, UserProfile } from "@/lib/types";
import { uploadAdminImage } from "@/lib/uploads";
import { useAuthStore } from "@/stores/auth-store";

type Analytics = {
  users: number;
  votes: number;
  revenue: number;
};

const selectClassName =
  "w-full rounded-md border border-black/10 bg-background px-4 py-2.5 text-sm text-text-primary shadow-soft outline-none transition duration-200 focus:border-primary focus:ring-2 focus:ring-primary/20 disabled:cursor-not-allowed disabled:bg-black/5 disabled:text-text-secondary";

export default function AdminPage() {
  const { accessToken } = useAuthStore();
  const [events, setEvents] = useState<Paginated<Event> | null>(null);
  const [, setParticipants] = useState<Paginated<Participant> | null>(null);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [isAdmin, setIsAdmin] = useState<boolean | null>(null);

  const [eventTitle, setEventTitle] = useState("");
  const [eventDescription, setEventDescription] = useState("");
  const [eventStart, setEventStart] = useState("");
  const [eventEnd, setEventEnd] = useState("");
  const [eventImageUrl, setEventImageUrl] = useState("");
  const [eventImageUploading, setEventImageUploading] = useState(false);

  const [participantName, setParticipantName] = useState("");
  const [participantEventId, setParticipantEventId] = useState("");
  const [participantPhoto, setParticipantPhoto] = useState("");
  const [participantPhotoUploading, setParticipantPhotoUploading] = useState(false);

  const [rulesEventId, setRulesEventId] = useState("");
  const [freeVotes, setFreeVotes] = useState(1);
  const [maxFreeVotes, setMaxFreeVotes] = useState(30);
  const [periodHours, setPeriodHours] = useState(24);
  const [paidPrice, setPaidPrice] = useState(10);
  const [paidWeight, setPaidWeight] = useState(1);
  const [targetUserId, setTargetUserId] = useState("");
  const [bonusVotes, setBonusVotes] = useState(1);
  const [users, setUsers] = useState<
    Array<{ id: string; phone: string; role: string; paid_vote_balance: number }>
  >([]);

  const eventOptions = events?.items ?? [];

  useEffect(() => {
    if (!accessToken) {
      setIsAdmin(null);
      return;
    }

    const load = async () => {
      try {
        setStatus(null);
        const me = await apiFetch<UserProfile>("/users/me", { token: accessToken });
        const admin = me.role === "admin";
        setIsAdmin(admin);
        if (!admin) return;

        const [eventsData, participantsData, analyticsData, usersData] = await Promise.all([
          apiFetch<Paginated<Event>>("/admin/events", { token: accessToken }),
          apiFetch<Paginated<Participant>>("/admin/participants", { token: accessToken }),
          apiFetch<Analytics>("/admin/analytics", { token: accessToken }),
          apiFetch<{ items: Array<{ id: string; phone: string; role: string; paid_vote_balance: number }> }>(
            "/admin/users",
            { token: accessToken },
          ),
        ]);

        setEvents(eventsData);
        setParticipants(participantsData);
        setAnalytics(analyticsData);
        setUsers(usersData.items);

        const firstEventId = eventsData.items[0]?.id ?? "";
        setParticipantEventId((current) => current || firstEventId);
        setRulesEventId((current) => current || firstEventId);
      } catch {
        setIsAdmin(false);
        setStatus("Не удалось загрузить админ-панель.");
      }
    };

    void load();
  }, [accessToken]);

  const createEvent = async () => {
    if (!accessToken) return;
    try {
      const normalizeDate = (value: string) => {
        if (!value) return value;
        return value.length === 10 ? `${value}T00:00:00` : value;
      };
      const created = await apiFetch<Event>("/admin/events", {
        method: "POST",
        token: accessToken,
        body: JSON.stringify({
          title: eventTitle,
          description: eventDescription,
          status: "draft",
          start_at: normalizeDate(eventStart),
          end_at: normalizeDate(eventEnd),
          branding: eventImageUrl ? { image_url: eventImageUrl } : {},
        }),
      });
      setStatus(`Создано событие: ${created.title}`);
      const updated = await apiFetch<Paginated<Event>>("/admin/events", { token: accessToken });
      setEvents(updated);
      setParticipantEventId((current) => current || created.id);
      setRulesEventId((current) => current || created.id);
    } catch {
      setStatus("Не удалось создать событие. Проверьте даты и права доступа.");
    }
  };

  const uploadEventImage = async (file: File | null) => {
    if (!accessToken || !file) return;
    setEventImageUploading(true);
    try {
      const url = await uploadAdminImage(file, accessToken);
      setEventImageUrl(url);
      setStatus("Картинка мероприятия загружена.");
    } catch {
      setStatus("Не удалось загрузить картинку мероприятия.");
    } finally {
      setEventImageUploading(false);
    }
  };

  const uploadParticipantPhoto = async (file: File | null) => {
    if (!accessToken || !file) return;
    setParticipantPhotoUploading(true);
    try {
      const url = await uploadAdminImage(file, accessToken);
      setParticipantPhoto(url);
      setStatus("Фото участника загружено.");
    } catch {
      setStatus("Не удалось загрузить фото участника.");
    } finally {
      setParticipantPhotoUploading(false);
    }
  };

  const updateEventStatus = async (eventId: string, status: Event["status"]) => {
    if (!accessToken) return;
    try {
      await apiFetch(`/admin/events/${eventId}`, {
        method: "PATCH",
        token: accessToken,
        body: JSON.stringify({ status }),
      });
      setEvents((prev) =>
        prev
          ? {
              ...prev,
              items: prev.items.map((item) => (item.id === eventId ? { ...item, status } : item)),
            }
          : prev,
      );
      setStatus("Статус события обновлён.");
    } catch {
      setStatus("Не удалось обновить статус события.");
    }
  };

  const createParticipant = async () => {
    if (!accessToken || !participantEventId) return;
    try {
      const created = await apiFetch<Participant>("/admin/participants", {
        method: "POST",
        token: accessToken,
        body: JSON.stringify({
          event_id: participantEventId,
          name: participantName,
          description: "",
          photo_url: participantPhoto || null,
        }),
      });
      setStatus(`Создан участник: ${created.name}`);
      const updated = await apiFetch<Paginated<Participant>>("/admin/participants", { token: accessToken });
      setParticipants(updated);
    } catch {
      setStatus("Не удалось создать участника.");
    }
  };

  const updateRules = async () => {
    if (!accessToken || !rulesEventId) return;
    try {
      await apiFetch(`/admin/rules/${rulesEventId}`, {
        method: "PUT",
        token: accessToken,
        body: JSON.stringify({
          free_votes_per_period: freeVotes,
          free_vote_period_hours: periodHours,
          max_free_votes_per_user: maxFreeVotes,
          paid_vote_price: paidPrice,
          paid_vote_weight: paidWeight,
        }),
      });
      setStatus("Правила обновлены.");
    } catch {
      setStatus("Не удалось обновить правила.");
    }
  };

  const addVotesToUser = async () => {
    if (!accessToken) return;
    try {
      const updated = await apiFetch<{ user_id: string; paid_vote_balance: number }>("/admin/users/votes", {
        method: "POST",
        token: accessToken,
        body: JSON.stringify({ user_id: targetUserId, votes: bonusVotes }),
      });
      setStatus("Голоса начислены пользователю.");
      setUsers((prev) =>
        prev.map((user) =>
          user.id === updated.user_id
            ? { ...user, paid_vote_balance: updated.paid_vote_balance }
            : user,
        ),
      );
    } catch {
      setStatus("Не удалось начислить голоса пользователю.");
    }
  };

  if (!accessToken) {
    return (
      <Card className="p-6 text-sm text-text-secondary">
        Войдите как администратор, чтобы открыть панель управления.
      </Card>
    );
  }

  if (isAdmin === false) {
    return <Card className="p-6 text-sm text-text-secondary">Доступ к админ-панели ограничен.</Card>;
  }

  return (
    <div className="space-y-8">
      <section>
        <p className="eyebrow">Администрирование</p>
        <h1 className="page-title mt-3">Панель управления</h1>
        <p className="page-copy mt-3 max-w-2xl">
          Управляйте мероприятиями, участниками, лимитами и отслеживайте аналитику.
        </p>
      </section>

      {status ? <Card className="p-4 text-sm text-primary-hover">{status}</Card> : null}

      <section className="grid gap-4 md:grid-cols-3">
        <Card className="p-5">
          <p className="eyebrow">Пользователи</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{analytics?.users ?? 0}</p>
        </Card>
        <Card className="p-5">
          <p className="eyebrow">Голоса</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{analytics?.votes ?? 0}</p>
        </Card>
        <Card className="p-5">
          <p className="eyebrow">Доход</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{analytics?.revenue ?? 0} ₽</p>
        </Card>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card className="p-5">
          <p className="text-sm font-semibold text-text-primary">Создать мероприятие</p>
          <div className="mt-4 space-y-3">
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Название мероприятия</label>
              <Input value={eventTitle} onChange={(event) => setEventTitle(event.target.value)} placeholder="Например: Кубок ДНР" />
            </div>
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Описание мероприятия</label>
              <textarea
                value={eventDescription}
                onChange={(event) => setEventDescription(event.target.value)}
                placeholder="Короткое описание и цели"
                className="min-h-24 w-full rounded-md border border-black/10 bg-background px-4 py-2.5 text-sm text-text-primary shadow-soft outline-none transition duration-200 placeholder:text-text-secondary/70 focus:border-primary focus:ring-2 focus:ring-primary/20"
                rows={3}
              />
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-text-secondary">Дата старта</label>
                <Input type="date" value={eventStart} onChange={(event) => setEventStart(event.target.value)} />
              </div>
              <div className="space-y-1">
                <label className="text-xs font-semibold text-text-secondary">Дата окончания</label>
                <Input type="date" value={eventEnd} onChange={(event) => setEventEnd(event.target.value)} />
              </div>
            </div>
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Картинка мероприятия</label>
              <Input
                type="file"
                accept="image/png,image/jpeg,image/webp,image/gif"
                onChange={(event) => void uploadEventImage(event.target.files?.[0] ?? null)}
                disabled={eventImageUploading}
              />
              {eventImageUrl ? (
                <p className="text-xs text-text-secondary">Файл загружен</p>
              ) : null}
            </div>
            <Button onClick={createEvent} fullWidth>Создать</Button>
          </div>
        </Card>

        <Card className="p-5">
          <p className="text-sm font-semibold text-text-primary">Добавить участника</p>
          <div className="mt-4 space-y-3">
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Имя участника</label>
              <Input value={participantName} onChange={(event) => setParticipantName(event.target.value)} placeholder="Название или имя" />
            </div>
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Мероприятие</label>
              <select
                value={participantEventId}
                onChange={(event) => setParticipantEventId(event.target.value)}
                className={selectClassName}
                disabled={eventOptions.length === 0}
              >
                {eventOptions.length === 0 ? (
                  <option value="">Нет доступных мероприятий</option>
                ) : null}
                {eventOptions.map((event) => (
                  <option key={event.id} value={event.id}>
                    {event.title} — {eventStatusLabels[event.status]}
                  </option>
                ))}
              </select>
            </div>
            <div className="space-y-1">
              <label className="text-xs font-semibold text-text-secondary">Загрузить фото участника</label>
              <Input
                type="file"
                accept="image/png,image/jpeg,image/webp,image/gif"
                onChange={(event) => void uploadParticipantPhoto(event.target.files?.[0] ?? null)}
                disabled={participantPhotoUploading}
              />
              {participantPhoto ? (
                <p className="text-xs text-text-secondary">Фото готово к сохранению</p>
              ) : null}
            </div>
            <Button onClick={createParticipant} variant="secondary" fullWidth disabled={!participantEventId}>
              Создать участника
            </Button>
          </div>
        </Card>
      </section>

      <Card className="p-5">
        <p className="text-sm font-semibold text-text-primary">Настройка правил голосования</p>
        <div className="mt-4 grid gap-3 md:grid-cols-4">
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Мероприятие</label>
            <select
              value={rulesEventId}
              onChange={(event) => setRulesEventId(event.target.value)}
              className={selectClassName}
              disabled={eventOptions.length === 0}
            >
              {eventOptions.length === 0 ? (
                <option value="">Нет доступных мероприятий</option>
              ) : null}
              {eventOptions.map((event) => (
                <option key={event.id} value={event.id}>
                  {event.title} — {eventStatusLabels[event.status]}
                </option>
              ))}
            </select>
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Бесплатных голосов за период</label>
            <Input type="number" value={freeVotes} onChange={(event) => setFreeVotes(Number(event.target.value))} />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Длительность периода (часы)</label>
            <Input type="number" value={periodHours} onChange={(event) => setPeriodHours(Number(event.target.value))} />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Цена платного голоса (₽)</label>
            <Input type="number" value={paidPrice} onChange={(event) => setPaidPrice(Number(event.target.value))} />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Вес платного голоса</label>
            <Input type="number" value={paidWeight} onChange={(event) => setPaidWeight(Number(event.target.value))} />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Макс. бесплатных голосов на пользователя</label>
            <Input type="number" value={maxFreeVotes} onChange={(event) => setMaxFreeVotes(Number(event.target.value))} />
          </div>
        </div>
        <Button onClick={updateRules} className="mt-4" disabled={!rulesEventId}>
          Обновить правила
        </Button>
      </Card>

      <Card className="p-5">
        <p className="text-sm font-semibold text-text-primary">Начислить голоса пользователю</p>
        <div className="mt-4 grid gap-3 md:grid-cols-3">
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">ID пользователя</label>
            <Input value={targetUserId} onChange={(event) => setTargetUserId(event.target.value)} placeholder="UUID пользователя" />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-text-secondary">Количество голосов</label>
            <Input type="number" value={bonusVotes} onChange={(event) => setBonusVotes(Number(event.target.value))} />
          </div>
        </div>
        <Button onClick={addVotesToUser} variant="secondary" className="mt-4">Начислить</Button>
        <div className="mt-4 space-y-2">
          <p className="text-xs font-semibold text-text-secondary">Список пользователей</p>
          {users.length === 0 ? (
            <p className="text-xs text-text-secondary">Нет пользователей</p>
          ) : (
            <div className="grid gap-2">
              {users.map((user) => (
                <button
                  key={user.id}
                  onClick={() => setTargetUserId(user.id)}
                  className="flex items-center justify-between rounded-md border border-black/10 px-3 py-2 text-left text-xs transition-colors duration-200 hover:border-primary/40"
                >
                  <div>
                    <p className="font-semibold text-text-primary">{user.phone}</p>
                    <p className="text-text-secondary">{user.id}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-text-secondary">Голоса: {user.paid_vote_balance}</p>
                    <p className="text-primary-hover">{user.role}</p>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      </Card>

      <Card className="p-5">
        <p className="text-sm font-semibold text-text-primary">События</p>
        <div className="mt-4 grid gap-3">
          {events?.items.map((event) => (
            <div key={event.id} className="flex items-center justify-between rounded-md border border-black/10 px-3 py-2">
              <div>
                <p className="text-sm font-semibold text-text-primary">{event.title}</p>
                <p className="text-xs text-text-secondary">{event.id}</p>
              </div>
              <select
                value={event.status}
                onChange={(eventValue) => updateEventStatus(event.id, eventValue.target.value as Event["status"])}
                className="rounded-md border border-black/10 bg-background px-3 py-2 text-xs text-text-primary outline-none focus:border-primary"
              >
                {eventStatusOptions.map((status) => (
                  <option key={status} value={status}>
                    {eventStatusLabels[status]}
                  </option>
                ))}
              </select>
            </div>
          )) ?? <p className="text-sm text-text-secondary">Нет событий</p>}
        </div>
      </Card>
    </div>
  );
}
