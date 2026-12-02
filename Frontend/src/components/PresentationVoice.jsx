import { useEffect, useState } from "react";
import VoiceAgent from "./VoiceAgent";
import { API, authHeaders } from "../lib/api";
import { isDemoAccount } from "../lib/demoAccount";
import { bananaMuffinReply } from "../presentation/bananaMuffinDemo";

export default function PresentationVoice({ recipeTitle, ...props }) {
  const [demoAccount, setDemoAccount] = useState(false);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const controller = new AbortController();

    async function checkAccount() {
      try {
        const response = await fetch(`${API}/me`, {
          headers: authHeaders(),
          signal: controller.signal,
        });
        const account = response.ok ? await response.json() : null;

        if (!controller.signal.aborted) {
          setDemoAccount(isDemoAccount(account));
        }
      } catch {
        // Keep normal live voice if the account cannot be checked.
      } finally {
        if (!controller.signal.aborted) setChecking(false);
      }
    }

    void checkAccount();
    return () => controller.abort();
  }, []);

  const name = recipeTitle || props.recipe?.split("\n")[0] || "";
  const isBlueberry = /blue blueberry muffins/i.test(name);
  const scripted = demoAccount && isBlueberry;

  if (checking) return <p>Preparing voice assistant…</p>;

  return (
    <>
      <VoiceAgent
        {...props}
        key={`${props.recipe}-${scripted}`}
        presentationReply={scripted ? bananaMuffinReply : undefined}
      />
    </>
  );
}