"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";

/**
 * One click into the review queue as the demo reviewer, for live demos. Renders
 * nothing unless the server has the demo sign-in switched on (DEMO_REVIEWER_EMAIL).
 */
export function DemoReviewerButton() {
  const auth = useAuth();
  const router = useRouter();
  const [enabled, setEnabled] = useState(false);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api.GET("/api/auth/demo-reviewer").then(({ data }) => {
      if (!cancelled) setEnabled(Boolean(data?.enabled));
    });
    return () => {
      cancelled = true;
    };
  }, []);

  if (!enabled) return null;

  async function open() {
    if (auth.status === "signed_in" && auth.user.role === "reviewer") {
      router.push("/review");
      return;
    }
    setPending(true);
    setError(null);
    const result = await auth.demoReviewerLogin();
    setPending(false);
    if (result.ok) router.push("/review");
    else setError(result.message);
  }

  return (
    <div className="flex flex-col gap-1">
      <button type="button" onClick={open} disabled={pending} className="btn btn-secondary btn-lg">
        {pending ? "Opening…" : "Open the reviewer view (demo) →"}
      </button>
      {error ? (
        <p role="alert" className="text-sm text-red-600 dark:text-red-400">
          {error}
        </p>
      ) : null}
    </div>
  );
}
