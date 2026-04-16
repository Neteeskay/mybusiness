"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";

import Card from "@/components/ui/Card";
import type { Participant } from "@/lib/types";

type Props = {
  eventId: string;
  initialParticipants: Participant[];
};

const fallbackImages = [
  "https://images.unsplash.com/photo-1489515217757-5fd1be406fef",
  "https://images.unsplash.com/photo-1520607162513-77705c0f0d4a",
  "https://images.unsplash.com/photo-1521737604893-d14cc237f11d",
];

export default function EventParticipantsClient({ eventId, initialParticipants }: Props) {
  const [participants, setParticipants] = useState(initialParticipants);
  const wsUrl = `${process.env.NEXT_PUBLIC_WS_BASE_URL ?? "wss://mybusiness.bytehack.ru"}/ws/leaderboard/${eventId}`;

  useEffect(() => {
    const socket = new WebSocket(wsUrl);
    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        if (payload.type !== "vote_update") return;
        setParticipants((prev) =>
          prev.map((item) =>
            item.id === payload.participant_id
              ? {
                  ...item,
                  total_votes: payload.total_votes,
                  free_votes: payload.free_votes,
                  paid_votes: payload.paid_votes,
                }
              : item,
          ),
        );
      } catch {
        return;
      }
    };
    return () => socket.close();
  }, [wsUrl]);

  const visible = participants.filter((participant) => Boolean(participant.id));

  return (
    <div className="grid gap-4 md:grid-cols-2">
      {visible.map((participant, index) => (
        <Link
          href={`/participant/${participant.id}`}
          key={participant.id}
          className="group block transition-transform duration-200 hover:-translate-y-0.5"
        >
          <Card className="overflow-hidden hover:border-primary/30 hover:shadow-interactive">
            <div className="relative h-40 w-full">
              <Image
                src={participant.photo_url ?? fallbackImages[index % fallbackImages.length]}
                alt={participant.name}
                fill
                unoptimized={Boolean(participant.photo_url?.startsWith("http://localhost") || participant.photo_url?.includes("/uploads/"))}
                className="object-cover"
                sizes="(max-width: 768px) 100vw, 50vw"
              />
            </div>
            <div className="flex items-center justify-between p-4">
              <div>
                <p className="font-semibold text-text-primary">{participant.name}</p>
                <p className="text-xs text-text-secondary">
                  Номинация: {participant.nomination_id ?? "общая"}
                </p>
              </div>
              <p className="text-base font-semibold text-primary-hover">{participant.total_votes}</p>
            </div>
          </Card>
        </Link>
      ))}
      {visible.length === 0 ? (
        <Card className="p-6 text-sm text-text-secondary">
          Участники пока не опубликованы.
        </Card>
      ) : null}
    </div>
  );
}
