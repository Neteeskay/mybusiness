"use client";

import Image from "next/image";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import RealtimeBadge from "@/components/RealtimeBadge";
import VotePanel from "@/components/VotePanel";
import Card from "@/components/ui/Card";
import { apiBaseUrl } from "@/lib/api";
import type { Participant, VoteResult } from "@/lib/types";

const fallback = "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429";

export default function ParticipantPage() {
  const params = useParams();
  const rawId = params?.id;
  const participantId = Array.isArray(rawId) ? rawId[0] : rawId;

  if (!participantId || participantId === "undefined") {
    return (
      <Card className="p-6 text-sm text-text-secondary">
        Некорректный участник. Вернитесь к списку участников и выберите снова.
      </Card>
    );
  }

  const [participant, setParticipant] = useState<Participant | null>(null);
  const [error, setError] = useState<string | null>(null);
  const wsUrl = useMemo(
    () =>
      `${process.env.NEXT_PUBLIC_WS_BASE_URL ?? "wss://mybusiness.bytehack.ru"}/ws/participants/${participantId}`,
    [participantId],
  );

  useEffect(() => {
    let active = true;
    fetch(`${apiBaseUrl()}/participants/${participantId}`)
      .then(async (response) => {
        if (!response.ok) {
          throw new Error("not_found");
        }
        return response.json();
      })
      .then((data) => {
        if (!active) return;
        setParticipant(data);
        setError(null);
      })
      .catch(() => {
        if (!active) return;
        setError("Участник не найден.");
      });
    return () => {
      active = false;
    };
  }, [participantId]);

  useEffect(() => {
    if (!participant) return;
    const socket = new WebSocket(wsUrl);
    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.participant_id === participant.id) {
          setParticipant((prev) =>
            prev
              ? {
                  ...prev,
                  total_votes: payload.total_votes,
                  free_votes: payload.free_votes,
                  paid_votes: payload.paid_votes,
                }
              : prev,
          );
        }
      } catch {
        return;
      }
    };
    return () => socket.close();
  }, [participant, wsUrl]);

  const handleVote = (result: VoteResult) => {
    setParticipant((prev) =>
      prev
        ? {
            ...prev,
            total_votes: result.total_votes,
            free_votes: result.free_votes,
            paid_votes: result.paid_votes,
          }
        : prev,
    );
  };

  if (error) {
    return <Card className="p-6 text-sm text-text-secondary">{error}</Card>;
  }

  if (!participant) {
    return <Card className="p-6 text-sm text-text-secondary">Загружаем карточку участника...</Card>;
  }

  return (
    <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px]">
      <section className="space-y-4">
        <div className="relative aspect-video overflow-hidden rounded-lg border border-black/5 bg-background shadow-soft">
          <Image
            src={participant.photo_url ?? fallback}
            alt={participant.name}
            fill
            unoptimized={Boolean(participant.photo_url?.startsWith("http://localhost") || participant.photo_url?.includes("/uploads/"))}
            className="object-cover"
            sizes="(max-width: 1024px) 100vw, 60vw"
          />
        </div>
        <RealtimeBadge label="Live результат" />
        <h1 className="page-title">{participant.name}</h1>
        <p className="page-copy max-w-2xl">{participant.description}</p>
      </section>

      <Card className="h-fit p-5">
        <p className="eyebrow">Текущий результат</p>
        <p className="mt-2 text-3xl font-semibold text-text-primary">{participant.total_votes}</p>
        <p className="text-xs text-text-secondary">
          Бесплатные: {participant.free_votes} · Платные: {participant.paid_votes}
        </p>
        <div className="mt-5">
          <VotePanel participantId={participant.id} onVote={handleVote} />
        </div>
      </Card>
    </div>
  );
}
