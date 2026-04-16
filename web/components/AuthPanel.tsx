"use client";

import { useState } from "react";

import Button from "@/components/ui/Button";
import Card from "@/components/ui/Card";
import Input from "@/components/ui/Input";
import { apiFetch } from "@/lib/api";
import { getDeviceFingerprint } from "@/lib/device";
import { useAuthStore } from "@/stores/auth-store";

type AuthSession = {
  phone: string;
  tokens: {
    access_token: string;
    refresh_token: string;
    expires_in: number;
  };
};

export default function AuthPanel() {
  const { accessToken, phone, setSession, clearSession } = useAuthStore();
  const [step, setStep] = useState<"phone" | "code">("phone");
  const [value, setValue] = useState("");
  const [code, setCode] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [devCode, setDevCode] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const requestCode = async () => {
    setStatus(null);
    setDevCode(null);
    setSubmitting(true);
    try {
      const response = await apiFetch<{ status: string; code?: string }>("/auth/request-code", {
        method: "POST",
        body: JSON.stringify({ phone: value }),
      });
      setStep("code");
      setStatus("Код отправлен.");
      if (response.code) {
        setDevCode(response.code);
      }
    } catch (error) {
      const message = String(error);
      if (message.includes("rate_limited")) {
        setStatus("Слишком частые запросы. Попробуйте чуть позже.");
      } else {
        setStatus("Не удалось запросить код.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const verifyCode = async () => {
    setStatus(null);
    setSubmitting(true);
    try {
      const session = await apiFetch<AuthSession>("/auth/verify-code", {
        method: "POST",
        body: JSON.stringify({ phone: value, code, device_fingerprint: getDeviceFingerprint() }),
      });
      setSession({
        accessToken: session.tokens.access_token,
        refreshToken: session.tokens.refresh_token,
        phone: session.phone,
      });
      setStatus("Вход выполнен.");
    } catch (error) {
      const message = String(error);
      if (message.includes("Invalid code")) {
        setStatus("Неверный код подтверждения.");
      } else if (message.includes("rate_limited")) {
        setStatus("Лимит попыток исчерпан. Попробуйте позже.");
      } else {
        setStatus("Не удалось выполнить вход.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  if (accessToken) {
    return (
      <Card className="p-5">
        <p className="text-sm text-text-secondary">Сессия активна</p>
        <p className="mt-2 text-lg font-semibold text-text-primary">{phone}</p>
        <Button onClick={clearSession} variant="secondary" fullWidth className="mt-4">
          Выйти
        </Button>
      </Card>
    );
  }

  return (
    <Card className="p-5">
      <p className="eyebrow">Вход</p>
      <p className="mt-2 text-sm text-text-secondary">
        Подтвердите номер телефона, чтобы голосовать и покупать голоса.
      </p>
      {step === "phone" ? (
        <div className="mt-4 space-y-3">
          <Input
            value={value}
            onChange={(event) => setValue(event.target.value)}
            placeholder="+7 900 000-00-00"
          />
          <Button onClick={requestCode} fullWidth disabled={submitting || !value.trim()}>
            {submitting ? "Отправка..." : "Получить код"}
          </Button>
        </div>
      ) : (
        <div className="mt-4 space-y-3">
          <Input
            value={code}
            onChange={(event) => setCode(event.target.value)}
            placeholder="Код из SMS"
          />
          {devCode ? (
            <div className="rounded-md border border-primary/20 bg-primary/10 px-3 py-2 text-xs text-primary-hover">
              Код для теста: {devCode}
            </div>
          ) : null}
          <Button onClick={verifyCode} fullWidth disabled={submitting || !code.trim()}>
            {submitting ? "Проверка..." : "Подтвердить"}
          </Button>
          <Button onClick={() => setStep("phone")} variant="secondary" fullWidth disabled={submitting}>
            Изменить номер
          </Button>
        </div>
      )}
      {status ? <p className="mt-3 text-xs text-primary-hover">{status}</p> : null}
    </Card>
  );
}
