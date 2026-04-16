"use client";

import { useMemo, useState } from "react";

import Button from "@/components/ui/Button";
import Input from "@/components/ui/Input";
import { apiFetch } from "@/lib/api";
import { getDeviceFingerprint } from "@/lib/device";
import type { Payment, VoteResult } from "@/lib/types";
import { useAuthStore } from "@/stores/auth-store";

type Props = {
  participantId: string;
  onVote: (result: VoteResult) => void;
};

export default function VotePanel({ participantId, onVote }: Props) {
  const { accessToken } = useAuthStore();
  const [status, setStatus] = useState<string | null>(null);
  const [paidCount, setPaidCount] = useState(1);
  const [captchaToken, setCaptchaToken] = useState<string | null>(null);
  const headers = useMemo(() => ({ "X-Device-Fingerprint": getDeviceFingerprint() }), []);

  const ensureCaptcha = async () => {
    try {
      const response = await apiFetch<{ captcha_token: string }>("/antifraud/captcha", {
        method: "POST",
      });
      setCaptchaToken(response.captcha_token);
      setStatus("CAPTCHA подтверждена. Попробуйте ещё раз.");
      return response.captcha_token;
    } catch {
      setStatus("Не удалось подтвердить CAPTCHA.");
      return null;
    }
  };

  const castFreeVote = async () => {
    if (!participantId) {
      setStatus("Не удалось определить участника.");
      return;
    }
    if (!accessToken) {
      setStatus("Требуется вход.");
      return;
    }
    try {
      const result = await apiFetch<VoteResult>("/votes/free", {
        method: "POST",
        token: accessToken,
        headers: {
          ...headers,
          ...(captchaToken ? { "X-Captcha-Token": captchaToken } : {}),
        },
        body: JSON.stringify({ participant_id: participantId }),
      });
      setStatus("Голос принят.");
      onVote(result);
    } catch (error) {
      const message = String(error);
      if (message.includes("captcha_required")) {
        await ensureCaptcha();
        setStatus("Подтвердите CAPTCHA и повторите.");
        return;
      }
      if (message.includes("insufficient_free_votes")) {
        setStatus("Недостаточно бесплатных голосов.");
        return;
      }
      if (message.includes("Event is not active")) {
        setStatus("Голосование недоступно: событие не активно.");
        return;
      }
      if (message.includes("free_vote_period_limit")) {
        setStatus("Лимит бесплатных голосов за период исчерпан.");
        return;
      }
      if (message.includes("free_vote_total_limit")) {
        setStatus("Лимит бесплатных голосов исчерпан.");
        return;
      }
      if (message.includes("rules_not_configured")) {
        setStatus("Правила голосования ещё не настроены.");
        return;
      }
      setStatus("Не удалось проголосовать.");
    }
  };

  const buyVotes = async () => {
    if (!accessToken) {
      setStatus("Требуется вход.");
      return;
    }
    try {
      const payment = await apiFetch<Payment>("/payments", {
        method: "POST",
        token: accessToken,
        body: JSON.stringify({ votes: paidCount, provider: "mock" }),
      });
      await apiFetch<Payment>("/payments/confirm", {
        method: "POST",
        token: accessToken,
        body: JSON.stringify({ payment_id: payment.id }),
      });
      setStatus("Платёж подтверждён. Голоса начислены.");
    } catch {
      setStatus("Платёж не прошёл.");
    }
  };

  const castPaidVote = async () => {
    if (!participantId) {
      setStatus("Не удалось определить участника.");
      return;
    }
    if (!accessToken) {
      setStatus("Требуется вход.");
      return;
    }
    try {
      const result = await apiFetch<VoteResult>("/votes/paid", {
        method: "POST",
        token: accessToken,
        headers: {
          ...headers,
          ...(captchaToken ? { "X-Captcha-Token": captchaToken } : {}),
        },
        body: JSON.stringify({ participant_id: participantId, votes: paidCount }),
      });
      setStatus("Платный голос принят.");
      onVote(result);
    } catch (error) {
      const message = String(error);
      if (message.includes("captcha_required")) {
        await ensureCaptcha();
        setStatus("Подтвердите CAPTCHA и повторите.");
        return;
      }
      if (message.includes("insufficient_balance")) {
        setStatus("Недостаточно платных голосов.");
        return;
      }
      if (message.includes("Event is not active")) {
        setStatus("Голосование недоступно: событие не активно.");
        return;
      }
      setStatus("Не удалось отправить платный голос.");
    }
  };

  return (
    <div className="space-y-3">
      <Button onClick={castFreeVote} fullWidth>
        Бесплатный голос
      </Button>
      <div className="flex items-center gap-3">
        <Input
          type="number"
          min={1}
          max={100}
          value={paidCount}
          onChange={(event) => setPaidCount(Number(event.target.value))}
          className="w-24 text-center"
        />
        <Button onClick={buyVotes} variant="secondary" className="flex-1">
          Купить
        </Button>
        <Button onClick={castPaidVote} className="flex-1">
          Платный голос
        </Button>
      </div>
      <Button onClick={ensureCaptcha} type="button" variant="secondary" fullWidth className="text-xs">
        Подтвердить CAPTCHA
      </Button>
      {status ? <p className="text-xs text-primary-hover">{status}</p> : null}
    </div>
  );
}
